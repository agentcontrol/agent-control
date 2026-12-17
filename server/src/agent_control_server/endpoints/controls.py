import datetime as dt
import uuid
from copy import deepcopy
from typing import Any

from agent_control_engine import list_evaluators
from agent_control_models import ControlDefinition, TemplateControlInput, UnrenderedTemplateControl
from agent_control_models.errors import ErrorCode, ValidationErrorItem
from agent_control_models.server import (
    AgentRef,
    CloneAndBindControlRequest,
    CloneAndBindControlResponse,
    ControlAttachments,
    ControlProjectsResponse,
    ControlSummary,
    ControlVersionSummary,
    CreateControlRequest,
    CreateControlResponse,
    DeleteControlResponse,
    GetControlDataResponse,
    GetControlResponse,
    GetControlSchemaResponse,
    GetControlVersionResponse,
    ListControlsResponse,
    ListControlVersionsResponse,
    PaginationInfo,
    PatchControlRequest,
    PatchControlResponse,
    PolicyRef,
    RenderControlTemplateRequest,
    RenderControlTemplateResponse,
    SetControlDataRequest,
    SetControlDataResponse,
    SlugName,
    TargetAttachmentRef,
    UpdateControlProjectsRequest,
    ValidateControlDataRequest,
    ValidateControlDataResponse,
)
from fastapi import APIRouter, Depends, Query, Request
from jsonschema_rs import ValidationError as JSONSchemaValidationError
from pydantic import TypeAdapter, ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth_framework import Operation, Principal, get_authorizer, require_operation
from ..auth_framework.core import IdentityResolver
from ..auth_framework.target_context import complete_target_context
from ..db import AsyncSessionLocal, get_async_db
from ..errors import (
    APIError,
    APIValidationError,
    ConflictError,
    DatabaseError,
    ForbiddenError,
    NotFoundError,
)
from ..feature_flags import project_controls_enabled
from ..logging_utils import get_logger
from ..models import Agent, AgentData, Control
from ..services.condition_traversal import iter_condition_leaves_with_paths
from ..services.control_bindings import ControlBindingsService
from ..services.control_definitions import parse_control_definition_or_api_error
from ..services.control_templates import (
    can_render_template,
    remap_template_api_error,
    render_template_control_input,
    validate_partial_template_values,
    validate_template_structure,
)
from ..services.controls import ControlService
from ..services.evaluator_utils import (
    parse_evaluator_ref_full,
    validate_config_against_schema,
)
from ..services.validation_paths import format_field_path

# Pagination constants
_DEFAULT_PAGINATION_LIMIT = 20
_MAX_PAGINATION_LIMIT = 100
_INVALID_PARAMETERS_MESSAGE = "Invalid config parameters for evaluator."
_CORRUPTED_CONTROL_DATA_MESSAGE = "Stored control data is corrupted and cannot be parsed."
_SCHEMA_VALIDATION_FAILED_MESSAGE = "Config does not satisfy the evaluator schema."

router = APIRouter(prefix="/controls", tags=["controls"])
template_router = APIRouter(prefix="/control-templates", tags=["controls"])

_logger = get_logger(__name__)

_CONTROL_NAME_UNIQUE_CONSTRAINTS = {
    "controls_name_key",
    "idx_controls_name_active",
    "idx_controls_namespace_name_active",
}
_CLONE_NAME_SUFFIX_HEX_LENGTH = 16
_GENERATED_CLONE_NAME_ATTEMPTS = 5
_TRUE_QUERY_VALUES = {"1", "true", "t", "yes", "y", "on"}
_SLUG_NAME_ADAPTER = TypeAdapter(SlugName)


def _ensure_same_namespace_authorization(
    *principals: Principal,
    detail: str = "Authorization resolved to different namespaces.",
    hint: str = "Use credentials that grant the required operations in the same namespace.",
) -> None:
    namespace_keys = {principal.namespace_key for principal in principals}
    if len(namespace_keys) == 1:
        return
    raise ForbiddenError(
        error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
        detail=detail,
        resource="ControlBinding",
        hint=hint,
    )


async def _authorize_control_sharing(
    request: Request, control_id: int, desired: set[uuid.UUID] | None = None
) -> tuple[str, ControlProjectsResponse]:
    operation = Operation.PROJECT_CONTROLS_SHARE
    authorizer = get_authorizer(operation)
    if (
        not project_controls_enabled()
        or not isinstance(authorizer, IdentityResolver)
        or not authorizer.binding_target_authorization
    ):
        raise ForbiddenError(
            error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
            detail="Project sharing is unavailable.",
        )
    identity = await authorizer.resolve_identity(request, operation)
    if not project_controls_enabled(identity):
        raise ForbiddenError(
            error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
            detail="Project sharing is unavailable.",
        )
    async with AsyncSessionLocal() as db:
        service = ControlService(db)
        control = await service.get_active_control_or_404(
            control_id,
            namespace_key=identity.namespace_key,
            include_project_controls=True,
            for_update=True,
        )
        current = set() if control.is_global else await service.get_project_ids(control)
        version = control.sharing_version
    if not current:
        raise NotFoundError(
            error_code=ErrorCode.CONTROL_NOT_FOUND,
            detail="A project-associated control with an active sharing scope was not found.",
            resource="Control",
        )
    changed = current ^ desired if desired is not None else set()
    principal = await authorizer.authorize(
        request,
        operation,
        {
            "current_project_ids": [str(id_) for id_ in sorted(current)],
            "changed_project_ids": [str(id_) for id_ in sorted(changed)],
        },
    )
    _ensure_same_namespace_authorization(identity, principal)
    sharing = ControlProjectsResponse(project_ids=sorted(current), version=version)
    return identity.namespace_key, sharing


@router.get("/{control_id}/projects", response_model=ControlProjectsResponse)
async def get_control_projects(control_id: int, request: Request) -> ControlProjectsResponse:
    """Read a control's sharing scope as a project sharing manager."""
    _, sharing = await _authorize_control_sharing(request, control_id)
    return sharing


@router.put("/{control_id}/projects", response_model=ControlProjectsResponse)
async def update_control_projects(
    control_id: int,
    request: UpdateControlProjectsRequest,
    http_request: Request,
    db: AsyncSession = Depends(get_async_db),
) -> ControlProjectsResponse:
    """Replace the project list after checking changed projects and remaining bindings."""
    desired = set(request.project_ids)
    namespace_key, sharing = await _authorize_control_sharing(http_request, control_id, desired)
    service = ControlService(db)
    control = await service.get_active_control_or_404(
        control_id, namespace_key=namespace_key, for_update=True, include_project_controls=True
    )
    if control.is_global or control.sharing_version != sharing.version or (
        sharing.version != request.expected_version
    ):
        raise ConflictError(
            error_code=ErrorCode.VALIDATION_ERROR,
            detail="The project list has changed. Reload the sharing settings and retry.",
        )
    await service.replace_project_links(
        control, current_ids=set(sharing.project_ids), project_ids=desired
    )
    await db.commit()
    return ControlProjectsResponse(project_ids=sorted(desired), version=control.sharing_version)


async def _authorize_control_mutation(
    request: Request, control_id: int, db: AsyncSession, org_operation: Operation
) -> Control:
    service = ControlService(db)
    authorizer = get_authorizer(org_operation)
    if (
        not project_controls_enabled()
        or not isinstance(authorizer, IdentityResolver)
        or not authorizer.binding_target_authorization
    ):
        principal = await authorizer.authorize(request, org_operation)
        return await service.get_active_control_or_404(
            control_id, namespace_key=principal.namespace_key, for_update=True
        )

    identity = await authorizer.resolve_identity(request, org_operation)
    if not project_controls_enabled(identity):
        principal = await authorizer.authorize(request, org_operation)
        return await service.get_active_control_or_404(
            control_id,
            namespace_key=principal.namespace_key,
            for_update=True,
        )
    async with AsyncSessionLocal() as scope_db:
        scope_service = ControlService(scope_db)
        current = await scope_service.get_active_control_or_404(
            control_id, namespace_key=identity.namespace_key, include_project_controls=True
        )
        is_global = current.is_global
        project_ids = set() if is_global else await scope_service.get_project_ids(current)

    if is_global:
        principal = await authorizer.authorize(request, org_operation)
    elif project_ids:
        principal = await get_authorizer(Operation.PROJECT_CONTROLS_UPDATE).authorize(
            request,
            Operation.PROJECT_CONTROLS_UPDATE,
            {"project_ids": [str(project_id) for project_id in sorted(project_ids)]},
        )
        if not project_controls_enabled(principal):
            raise ForbiddenError(
                error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                detail="Project-scoped control authoring is unavailable.",
            )
    else:
        raise NotFoundError(
            error_code=ErrorCode.CONTROL_NOT_FOUND, detail="Control not found.", resource="Control"
        )

    _ensure_same_namespace_authorization(identity, principal)
    control = await service.get_active_control_or_404(
        control_id,
        namespace_key=identity.namespace_key,
        for_update=True,
        include_project_controls=True,
    )
    if control.is_global != is_global or (
        not is_global and await service.get_project_ids(control) != project_ids
    ):
        raise ConflictError(
            error_code=ErrorCode.VALIDATION_ERROR,
            detail="Control project access changed while the operation was being authorized.",
            hint="Reload the control and retry.",
        )
    return control


async def _authorize_control_update(
    request: Request, control_id: int, db: AsyncSession = Depends(get_async_db)
) -> Control:
    return await _authorize_control_mutation(request, control_id, db, Operation.CONTROLS_UPDATE)


async def _authorize_control_delete(
    request: Request, control_id: int, db: AsyncSession = Depends(get_async_db)
) -> Control:
    return await _authorize_control_mutation(request, control_id, db, Operation.CONTROLS_DELETE)


async def _clone_and_bind_context(request: Request) -> dict[str, Any]:
    """Validate the clone target before requesting binding authorization."""
    try:
        body = await request.json()
    except ValueError:  # empty or non-JSON body is validated below
        body = None
    target_binding = body.get("target_binding") if isinstance(body, dict) else None
    target_context = complete_target_context(
        target_binding if isinstance(target_binding, dict) else None
    )
    if target_context is None:
        raise APIValidationError(
            error_code=ErrorCode.VALIDATION_ERROR,
            detail="Clone-and-bind requires a target_binding with target_type and target_id.",
            hint=(
                "Pass target_binding.target_type and target_binding.target_id in the JSON body, "
                "not as query parameters."
            ),
        )
    return target_context


def _attachment_target_context(request: Request) -> dict[str, str] | None:
    """Return target context only when both attachment identifiers are valid."""
    return complete_target_context(
        {
            "target_type": request.query_params.get("attachment_target_type"),
            "target_id": request.query_params.get("attachment_target_id"),
        }
    )


def _control_not_found(control_id: int) -> NotFoundError:
    return NotFoundError(
        error_code=ErrorCode.CONTROL_NOT_FOUND,
        detail=f"Control with ID '{control_id}' not found",
        resource="Control",
        resource_id=str(control_id),
        hint="Verify the control ID is correct and the control has been created.",
    )


async def _authorize_control_read(
    control_id: int,
    request: Request,
    attachment_target_type: str | None = Query(None, description="Stream target type"),
    attachment_target_id: str | None = Query(None, description="Stream target ID"),
    db: AsyncSession = Depends(get_async_db),
    principal: Principal = Depends(require_operation(Operation.CONTROLS_READ)),
) -> Control:
    """Authorize stream reads by the resolved project and unscoped reads by sharing access."""
    service = ControlService(db)
    control = await service.get_control_or_404(
        control_id,
        namespace_key=principal.namespace_key,
        include_project_controls=project_controls_enabled(principal),
    )
    if control.is_global:
        return control

    if attachment_target_type is not None or attachment_target_id is not None:
        target = _attachment_target_context(request)
        if target is None:
            raise APIValidationError(
                error_code=ErrorCode.VALIDATION_ERROR,
                detail="Supply valid attachment_target_type and attachment_target_id together.",
            )
        operation = Operation.CONTROL_BINDINGS_READ
        grant = await get_authorizer(operation).authorize(request, operation, target)
        _ensure_same_namespace_authorization(principal, grant)
        if (
            not project_controls_enabled(grant)
            or grant.project_id is None
            or grant.project_id not in await service.get_project_ids(control)
        ):
            raise _control_not_found(control_id)
        return control

    project_ids = await service.get_project_ids(control)
    if not project_ids:
        raise _control_not_found(control_id)
    # The existing sharing check permits an owner or editor of any associated
    # project. Reading a definition does not require edit access to every project.
    operation = Operation.PROJECT_CONTROLS_SHARE
    try:
        grant = await get_authorizer(operation).authorize(
            request,
            operation,
            {
                "current_project_ids": [str(project_id) for project_id in sorted(project_ids)],
                "changed_project_ids": [],
            },
        )
    except ForbiddenError:
        raise _control_not_found(control_id) from None
    _ensure_same_namespace_authorization(principal, grant)
    if not project_controls_enabled(grant) or project_ids != await service.get_project_ids(control):
        raise _control_not_found(control_id)
    return control


async def _catalog_org_principal(
    request: Request, eligible_for_target: bool = False
) -> Principal | None:
    eligible_for_target = eligible_for_target and project_controls_enabled()
    try:
        return await get_authorizer(Operation.CONTROLS_READ).authorize(
            request, Operation.CONTROLS_READ
        )
    except ForbiddenError:
        if not eligible_for_target:
            raise
        return None


async def _optional_attachment_target_principal(
    request: Request, eligible_for_target: bool = False
) -> Principal | None:
    eligible_for_target = eligible_for_target and project_controls_enabled()
    include_attachments = request.query_params.get("include_attachments", "")
    if not eligible_for_target and include_attachments.lower() not in _TRUE_QUERY_VALUES:
        return None
    target_context = _attachment_target_context(request)
    if target_context is None:
        return None
    return await get_authorizer(Operation.CONTROL_BINDINGS_READ).authorize(
        request,
        Operation.CONTROL_BINDINGS_READ,
        target_context,
    )


def _generated_clone_name(source_id: int, source_name: str) -> str:
    """Return a slug-safe default name for a cloned control."""
    suffix = f"-clone-{uuid.uuid4().hex[:_CLONE_NAME_SUFFIX_HEX_LENGTH]}"
    candidate = f"{source_name[: 255 - len(suffix)]}{suffix}"
    try:
        return _SLUG_NAME_ADAPTER.validate_python(candidate)
    except ValidationError:
        return _SLUG_NAME_ADAPTER.validate_python(f"control-{source_id}{suffix}")


async def _resolve_clone_name(
    control_service: ControlService,
    *,
    namespace_key: str,
    source_id: int,
    source_name: str,
    requested_name: str | None,
) -> str:
    if requested_name is not None:
        if await control_service.active_control_name_exists(
            requested_name, namespace_key=namespace_key
        ):
            raise ConflictError(
                error_code=ErrorCode.CONTROL_NAME_CONFLICT,
                detail=f"Control with name '{requested_name}' already exists",
                resource="Control",
                resource_id=requested_name,
                hint="Choose a different clone name.",
            )
        return requested_name

    for _ in range(_GENERATED_CLONE_NAME_ATTEMPTS):
        clone_name = _generated_clone_name(source_id, source_name)
        if not await control_service.active_control_name_exists(
            clone_name, namespace_key=namespace_key
        ):
            return clone_name

    raise ConflictError(
        error_code=ErrorCode.CONTROL_NAME_CONFLICT,
        detail="Could not generate a unique clone name.",
        resource="Control",
        resource_id=source_name,
        hint="Retry the request or provide an explicit clone name.",
    )


def _validate_attachment_filters(
    *,
    include_attachments: bool,
    attachment_target_type: str | None,
    attachment_target_id: str | None,
) -> None:
    if include_attachments:
        if (attachment_target_type is None) != (attachment_target_id is None):
            raise APIValidationError(
                error_code=ErrorCode.VALIDATION_ERROR,
                detail="Attachment target filters must be supplied together.",
                resource="Control",
                hint=(
                    "Set both attachment_target_type and attachment_target_id, "
                    "or remove both filters."
                ),
                errors=[
                    ValidationErrorItem(
                        resource="Control",
                        field=(
                            "attachment_target_type"
                            if attachment_target_type is None
                            else "attachment_target_id"
                        ),
                        code="missing_required_parameter",
                        message=(
                            "Set attachment_target_type and attachment_target_id "
                            "together."
                        ),
                    )
                ],
            )
        return
    if attachment_target_type is None and attachment_target_id is None:
        return
    raise APIValidationError(
        error_code=ErrorCode.VALIDATION_ERROR,
        detail="Attachment target filters require include_attachments=true.",
        resource="Control",
        hint="Set include_attachments=true or remove attachment target filters.",
        errors=[
            ValidationErrorItem(
                resource="Control",
                field="include_attachments",
                code="missing_required_parameter",
                message=(
                    "Set include_attachments=true when using attachment_target_type "
                    "or attachment_target_id."
                ),
            )
        ],
    )


def _serialize_control_data(
    control_data: ControlDefinition | UnrenderedTemplateControl,
) -> dict[str, object]:
    """Serialize control data for JSONB storage."""
    data_json = control_data.model_dump(
        mode="json",
        by_alias=True,
        exclude_none=True,
        exclude_unset=True,
    )
    if "scope" in data_json and isinstance(data_json["scope"], dict):
        data_json["scope"] = {
            k: v for k, v in data_json["scope"].items() if v is not None
        }
    # Always persist enabled explicitly so _enabled_from_stored_payload reads
    # the correct value (especially for unrendered templates where enabled=False).
    if "enabled" not in data_json:
        data_json["enabled"] = control_data.enabled
    return data_json


def _is_template_backed_payload(data: object) -> bool:
    """Return whether stored control JSON contains template metadata."""
    return isinstance(data, dict) and data.get("template") is not None


def _is_unrendered_template(data: object) -> bool:
    """Return whether stored control JSON is an unrendered template."""
    return (
        isinstance(data, dict)
        and data.get("template") is not None
        and data.get("condition") is None
    )


def _parse_stored_control_data(
    data: dict[str, object],
    *,
    control_name: str,
    control_id: int,
) -> ControlDefinition | UnrenderedTemplateControl:
    """Parse stored JSONB into the appropriate model type."""
    if _is_unrendered_template(data):
        try:
            return UnrenderedTemplateControl.model_validate(data)
        except ValidationError:
            raise APIValidationError(
                error_code=ErrorCode.CORRUPTED_DATA,
                detail=f"Control '{control_name}' has corrupted unrendered template data",
                resource="Control",
                resource_id=str(control_id),
                hint=f"Update the control data using PUT /api/v1/controls/{control_id}/data.",
                errors=[
                    ValidationErrorItem(
                        resource="Control",
                        field="data",
                        code="corrupted_data",
                        message="Stored unrendered template data is invalid.",
                    )
                ],
            )

    return parse_control_definition_or_api_error(
        data,
        detail=f"Control '{control_name}' has invalid data",
        hint=f"Update the control data using PUT /api/v1/controls/{control_id}/data.",
        field_prefix=None,
    )


def _enabled_from_stored_payload(data: object) -> bool:
    """Return the persisted enabled flag, defaulting to True when absent."""
    if not isinstance(data, dict):
        return True
    raw_enabled = data.get("enabled", True)
    return raw_enabled if type(raw_enabled) is bool else True


def _template_backed_raw_update_conflict(control_id: int) -> ConflictError:
    """Return the v1 conflict raised when raw data updates target template-backed controls."""
    return ConflictError(
        error_code=ErrorCode.CONTROL_TEMPLATE_CONFLICT,
        detail="Template-backed controls cannot be updated with raw control data in v1",
        resource="Control",
        resource_id=str(control_id),
        hint=(
            "Submit template input to update this control, or delete and recreate "
            "it as a raw control."
        ),
        errors=[
            ValidationErrorItem(
                resource="Control",
                field="data",
                code="template_backed_control_conflict",
                message="Template-backed controls must be updated with template input.",
            )
        ],
    )


def _is_control_name_conflict(error: IntegrityError) -> bool:
    """Return whether an IntegrityError came from the active-control name uniqueness guard."""
    diag = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
    if diag in _CONTROL_NAME_UNIQUE_CONSTRAINTS:
        return True

    error_text = " ".join(
        part for part in (str(error.orig), str(error)) if part and part != "None"
    )
    return any(name in error_text for name in _CONTROL_NAME_UNIQUE_CONSTRAINTS)


async def _render_and_validate_template_input(
    template_input: TemplateControlInput,
    *,
    db: AsyncSession,
    namespace_key: str,
    enabled: bool = True,
) -> ControlDefinition:
    """Render a template-backed input and validate evaluator config."""
    rendered = render_template_control_input(template_input, enabled=enabled)
    try:
        await _validate_control_definition(
            rendered.control,
            db,
            namespace_key=namespace_key,
        )
    except APIValidationError as exc:
        raise remap_template_api_error(
            exc,
            reverse_path_map=rendered.reverse_path_map,
            template=template_input.template,
        ) from exc
    return rendered.control


async def _materialize_control_input(
    control_input: ControlDefinition | TemplateControlInput,
    *,
    db: AsyncSession,
    namespace_key: str,
    current_payload: object | None = None,
    control_id: int | None = None,
) -> ControlDefinition | UnrenderedTemplateControl:
    """Resolve raw or template-backed input into a validated control or unrendered template."""
    if isinstance(control_input, TemplateControlInput):
        if can_render_template(control_input):
            enabled = (
                True if current_payload is None else _enabled_from_stored_payload(current_payload)
            )
            return await _render_and_validate_template_input(
                control_input,
                db=db,
                namespace_key=namespace_key,
                enabled=enabled,
            )

        # Incomplete values - only allowed for new controls or already-unrendered
        # templates.  Updating a rendered control with incomplete values is
        # rejected to prevent silently stripping rendered fields.
        current_is_rendered = (
            current_payload is not None
            and isinstance(current_payload, dict)
            and current_payload.get("condition") is not None
        )
        if current_is_rendered:
            # Force a full render attempt so the caller gets a clear error
            # about which required parameters are missing.
            enabled = _enabled_from_stored_payload(current_payload)
            return await _render_and_validate_template_input(
                control_input,
                db=db,
                namespace_key=namespace_key,
                enabled=enabled,
            )

        validate_template_structure(control_input.template)
        validate_partial_template_values(
            control_input.template, control_input.template_values,
        )
        return UnrenderedTemplateControl(
            template=control_input.template,
            template_values=dict(control_input.template_values),
            enabled=False,
        )

    if current_payload is not None and _is_template_backed_payload(current_payload):
        if control_id is None:
            raise RuntimeError("control_id is required for template-backed raw updates")
        raise _template_backed_raw_update_conflict(control_id)

    await _validate_control_definition(
        control_input,
        db,
        namespace_key=namespace_key,
    )
    return control_input


async def _validate_control_definition(
    control_def: ControlDefinition,
    db: AsyncSession,
    *,
    namespace_key: str,
) -> None:
    """Validate evaluator config for definitions referencing known global evaluators.

    Agent-scoped evaluators must exist on the referenced agent. Builtin and external
    names that are not loaded in this process are accepted without config checks.
    """
    available_evaluators = list_evaluators()
    agent_data_by_name: dict[str, AgentData] = {}
    for field_prefix, leaf in iter_condition_leaves_with_paths(
        control_def.condition,
        path="data.condition",
    ):
        leaf_parts = leaf.leaf_parts()
        if leaf_parts is None:
            continue
        _, evaluator_spec = leaf_parts

        evaluator_ref = evaluator_spec.name
        parsed = parse_evaluator_ref_full(evaluator_ref)

        if parsed.type == "agent":
            agent_namespace = parsed.namespace
            if agent_namespace is None:
                continue

            agent_data = agent_data_by_name.get(agent_namespace)
            if agent_data is None:
                agent_result = await db.execute(
                    select(Agent).where(
                        Agent.name == agent_namespace,
                        Agent.namespace_key == namespace_key,
                    )
                )
                agent = agent_result.scalars().first()
                if agent is None:
                    raise NotFoundError(
                        error_code=ErrorCode.AGENT_NOT_FOUND,
                        detail=f"Agent '{agent_namespace}' not found",
                        resource="Agent",
                        resource_id=agent_namespace,
                        hint=(
                            "Ensure the agent exists before creating controls "
                            "that reference its evaluators."
                        ),
                    )

                try:
                    agent_data = AgentData.model_validate(agent.data)
                except ValidationError as e:
                    raise APIValidationError(
                        error_code=ErrorCode.CORRUPTED_DATA,
                        detail=f"Agent '{parsed.namespace}' has invalid data",
                        resource="Agent",
                        errors=[
                            ValidationErrorItem(
                                resource="Agent",
                                field=format_field_path(err.get("loc", ())),
                                code=err.get("type", "validation_error"),
                                message=err.get("msg", "Validation failed"),
                            )
                            for err in e.errors()
                        ],
                    ) from e
                agent_data_by_name[agent_namespace] = agent_data

            evaluator = next(
                (e for e in (agent_data.evaluators or []) if e.name == parsed.local_name),
                None,
            )
            if evaluator is None:
                available = [e.name for e in (agent_data.evaluators or [])]
                raise APIValidationError(
                    error_code=ErrorCode.EVALUATOR_NOT_FOUND,
                    detail=(
                        f"Evaluator '{parsed.local_name}' is not registered "
                        f"with agent '{agent_namespace}'"
                    ),
                    resource="Evaluator",
                    hint=(
                        f"Register it via initAgent first. "
                        f"Available evaluators: {available or 'none'}."
                    ),
                    errors=[
                        ValidationErrorItem(
                            resource="Control",
                            field=f"{field_prefix}.evaluator.name",
                            code="evaluator_not_found",
                            message=(
                                f"Evaluator '{parsed.local_name}' not found "
                                f"on agent '{agent_namespace}'"
                            ),
                            value=evaluator_ref,
                        )
                    ],
                )

            if evaluator.config_schema:
                try:
                    validate_config_against_schema(
                        evaluator_spec.config,
                        evaluator.config_schema,
                    )
                except JSONSchemaValidationError:
                    raise APIValidationError(
                        error_code=ErrorCode.INVALID_CONFIG,
                        detail=f"Config validation failed for evaluator '{evaluator_ref}'",
                        resource="Control",
                        hint=(
                            "Check the evaluator's config schema for required fields and types."
                        ),
                        errors=[
                            ValidationErrorItem(
                                resource="Control",
                                field=f"{field_prefix}.evaluator.config",
                                code="schema_validation_error",
                                message=_SCHEMA_VALIDATION_FAILED_MESSAGE,
                            )
                        ],
                    )
            continue

        evaluator_cls = available_evaluators.get(parsed.name)
        if evaluator_cls is None:
            # Global (builtin / external) evaluators may be absent from this runtime
            # (optional packages, forward compatibility). Store the definition without
            # config validation; evaluation will fail later if the evaluator is missing.
            continue

        try:
            evaluator_cls.config_model(**evaluator_spec.config)
        except ValidationError as e:
            raise APIValidationError(
                error_code=ErrorCode.INVALID_CONFIG,
                detail=f"Config validation failed for evaluator '{parsed.name}'",
                resource="Control",
                hint="Check the evaluator's config schema for required fields and types.",
                errors=[
                    ValidationErrorItem(
                        resource="Control",
                        field=(
                            f"{field_prefix}.evaluator.config."
                            f"{format_field_path(err.get('loc', ())) or ''}"
                        ).rstrip("."),
                        code=err.get("type", "validation_error"),
                        message=err.get("msg", "Validation failed"),
                    )
                    for err in e.errors()
                ],
            )
        except TypeError:
            _logger.warning(
                "Config validation raised TypeError for evaluator '%s'",
                parsed.name,
                exc_info=True,
            )
            raise APIValidationError(
                error_code=ErrorCode.INVALID_CONFIG,
                detail=f"Invalid config parameters for evaluator '{parsed.name}'",
                resource="Control",
                hint="Check the evaluator's config schema for valid parameter names.",
                errors=[
                    ValidationErrorItem(
                        resource="Control",
                        field=f"{field_prefix}.evaluator.config",
                        code="invalid_parameters",
                        message=_INVALID_PARAMETERS_MESSAGE,
                    )
                ],
            )


@template_router.post(
    "/render",
    response_model=RenderControlTemplateResponse,
    response_model_exclude_none=True,
    summary="Render a control template preview",
    response_description="Rendered control preview",
)
# Rendering is part of the authoring flow, so require create access.
async def render_control_template(
    request: RenderControlTemplateRequest,
    db: AsyncSession = Depends(get_async_db),
    principal: Principal = Depends(require_operation(Operation.CONTROLS_CREATE)),
) -> RenderControlTemplateResponse:
    """Render a template-backed control without persisting it."""
    control_def = await _render_and_validate_template_input(
        TemplateControlInput(
            template=request.template,
            template_values=request.template_values,
        ),
        db=db,
        namespace_key=principal.namespace_key,
        enabled=True,
    )
    return RenderControlTemplateResponse(control=control_def)


@router.put(
    "",
    response_model=CreateControlResponse,
    summary="Create a new control",
    response_description="Created control ID",
)
async def create_control(
    request: CreateControlRequest,
    http_request: Request,
    db: AsyncSession = Depends(get_async_db),
) -> CreateControlResponse:
    """
    Create a new control with a unique name.

    Controls define protection logic and can be added to policies.
    Control data is required and is validated before anything is inserted.

    Args:
        request: Control creation request with unique name and data
        db: Database session (injected)

    Returns:
        CreateControlResponse with the new control's ID

    Raises:
        HTTPException 409: Control with this name already exists
        HTTPException 500: Database error during creation
    """
    project_ids = set(request.project_ids or [])
    if project_ids:
        operation = Operation.PROJECT_CONTROLS_CREATE
        authorizer = get_authorizer(operation)
        if (
            not project_controls_enabled()
            or not isinstance(authorizer, IdentityResolver)
            or not authorizer.binding_target_authorization
        ):
            raise ForbiddenError(
                error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                detail="Project-associated control creation is unavailable.",
            )
        principal = await authorizer.authorize(
            http_request, operation, {"project_ids": [str(id_) for id_ in sorted(project_ids)]}
        )
        if not project_controls_enabled(principal):
            raise ForbiddenError(
                error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                detail="Project-scoped control authoring is unavailable.",
            )
    else:
        operation = Operation.CONTROLS_CREATE
        principal = await get_authorizer(operation).authorize(http_request, operation)
    control_service = ControlService(db)

    # Uniqueness check
    namespace_key = principal.namespace_key
    if await control_service.active_control_name_exists(
        request.name, namespace_key=namespace_key
    ):
        raise ConflictError(
            error_code=ErrorCode.CONTROL_NAME_CONFLICT,
            detail=f"Control with name '{request.name}' already exists",
            resource="Control",
            resource_id=request.name,
            hint="Choose a different name or update the existing control.",
        )

    control_def = await _materialize_control_input(
        request.data,
        db=db,
        namespace_key=namespace_key,
    )
    control_data = _serialize_control_data(control_def)

    control = control_service.create_control(
        namespace_key=namespace_key,
        name=request.name,
        data=control_data,
        is_global=not project_ids,
    )
    try:
        await control_service.create_version(
            control,
            event_type="created",
            note="Initial creation",
        )
        await control_service.add_project_links(control, project_ids)
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if _is_control_name_conflict(exc):
            raise ConflictError(
                error_code=ErrorCode.CONTROL_NAME_CONFLICT,
                detail=f"Control with name '{request.name}' already exists",
                resource="Control",
                resource_id=request.name,
                hint="Choose a different name or update the existing control.",
            )
        _logger.error(
            "Failed to create control '%s' due to integrity error",
            request.name,
            exc_info=True,
        )
        raise DatabaseError(
            detail=f"Failed to create control '{request.name}': database error",
            resource="Control",
            operation="create",
        )
    except Exception:
        await db.rollback()
        _logger.error(
            f"Failed to create control '{request.name}'",
            exc_info=True,
        )
        raise DatabaseError(
            detail=f"Failed to create control '{request.name}': database error",
            resource="Control",
            operation="create",
        )
    return CreateControlResponse(control_id=control.id)


@router.post(
    "/{control_id}/clone-and-bind",
    response_model=CloneAndBindControlResponse,
    summary="Clone a control and bind the clone to a target",
    response_description="Created clone and binding identifiers",
)
async def clone_and_bind_control(
    control_id: int,
    request: CloneAndBindControlRequest,
    db: AsyncSession = Depends(get_async_db),
    principal: Principal = Depends(require_operation(Operation.CONTROLS_CREATE)),
    read_principal: Principal = Depends(require_operation(Operation.CONTROLS_READ)),
    binding_principal: Principal = Depends(
        require_operation(
            Operation.CONTROL_BINDINGS_WRITE,
            context_builder=_clone_and_bind_context,
        )
    ),
) -> CloneAndBindControlResponse:
    """Clone an active control and attach the clone to an opaque target."""
    _ensure_same_namespace_authorization(
        principal,
        read_principal,
        binding_principal,
        detail="Clone authorization resolved to different namespaces.",
        hint=(
            "Use credentials that grant source read, control creation, and target "
            "binding in the same namespace."
        ),
    )

    namespace_key = principal.namespace_key
    control_service = ControlService(db)
    bindings_service = ControlBindingsService(db)

    source = await control_service.get_active_control_or_404(
        control_id,
        namespace_key=namespace_key,
        for_update=True,
    )
    clone_name = await _resolve_clone_name(
        control_service,
        namespace_key=namespace_key,
        source_id=source.id,
        source_name=source.name,
        requested_name=request.name,
    )

    clone = control_service.create_control(
        namespace_key=namespace_key,
        name=clone_name,
        data=deepcopy(source.data),
        cloned_from_control_id=source.id,
    )
    try:
        await control_service.create_version(
            clone,
            event_type="cloned",
            note=f"Cloned from control {source.id}",
        )
        binding = await bindings_service.create_binding(
            namespace_key=namespace_key,
            target_type=request.target_binding.target_type,
            target_id=request.target_binding.target_id,
            control_id=clone.id,
            enabled=request.target_binding.enabled,
        )
        await db.commit()
    except APIError:
        await db.rollback()
        raise
    except IntegrityError as exc:
        await db.rollback()
        if _is_control_name_conflict(exc):
            raise ConflictError(
                error_code=ErrorCode.CONTROL_NAME_CONFLICT,
                detail=f"Control with name '{clone_name}' already exists",
                resource="Control",
                resource_id=clone_name,
                hint="Choose a different clone name.",
            )
        _logger.error(
            "Failed to clone control '%s' due to integrity error",
            source.name,
            exc_info=True,
        )
        raise DatabaseError(
            detail=f"Failed to clone control '{source.id}': database error",
            resource="Control",
            operation="clone_and_bind",
        )
    except Exception:
        await db.rollback()
        _logger.error(
            "Failed to clone and bind control '%s'",
            source.name,
            exc_info=True,
        )
        raise DatabaseError(
            detail=f"Failed to clone control '{source.id}': database error",
            resource="Control",
            operation="clone_and_bind",
        )

    return CloneAndBindControlResponse(
        id=clone.id,
        name=clone.name,
        cloned_from_control_id=source.id,
        binding_id=binding.id,
    )


@router.get(
    "/schema",
    response_model=GetControlSchemaResponse,
    summary="Get control definition JSON schema",
    response_description="JSON schema for ControlDefinition",
)
# Public schema metadata: no tenant state, no auth operation.
async def get_control_schema() -> GetControlSchemaResponse:
    """Return the canonical JSON schema for ControlDefinition."""
    return GetControlSchemaResponse(
        schema=ControlDefinition.model_json_schema(by_alias=True)
    )


@router.get(
    "/{control_id}",
    response_model=GetControlResponse,
    summary="Get control details",
    response_description="Control metadata and configuration",
)
async def get_control(
    control_id: int,
    control: Control = Depends(_authorize_control_read),
) -> GetControlResponse:
    """
    Retrieve a control by ID including its name and configuration data.

    Args:
        control_id: ID of the control
        db: Database session (injected)

    Returns:
        GetControlResponse with control id, name, and data

    Raises:
        HTTPException 404: Control not found
    """
    if control.deleted_at is not None:
        raise _control_not_found(control_id)
    control_data = _parse_stored_control_data(
        control.data,
        control_name=control.name,
        control_id=control_id,
    )

    return GetControlResponse(
        id=control.id,
        name=control.name,
        is_global=None if control.is_global else False,
        cloned_from_control_id=control.cloned_from_control_id,
        data=control_data,
    )


@router.get(
    "/{control_id}/data",
    response_model=GetControlDataResponse,
    response_model_exclude_none=True,
    summary="Get control configuration data",
    response_description="Control data payload",
)
async def get_control_data(
    control_id: int,
    control: Control = Depends(_authorize_control_read),
) -> GetControlDataResponse:
    """
    Retrieve the configuration data for a control.

    Control data is a JSONB field that must follow the ControlDefinition schema.

    Args:
        control_id: ID of the control
        db: Database session (injected)

    Returns:
        GetControlDataResponse with validated ControlDefinition

    Raises:
        HTTPException 404: Control not found
        HTTPException 422: Control data is corrupted
    """
    if control.deleted_at is not None:
        raise _control_not_found(control_id)
    control_data = _parse_stored_control_data(
        control.data,
        control_name=control.name,
        control_id=control_id,
    )
    return GetControlDataResponse(data=control_data)


@router.get(
    "/{control_id}/versions",
    response_model=ListControlVersionsResponse,
    summary="List control version history",
    response_description="Paginated control version summaries",
)
async def list_control_versions(
    control_id: int,
    cursor: int | None = Query(
        None, description="Version number to start after (newest-first pagination)"
    ),
    limit: int = Query(_DEFAULT_PAGINATION_LIMIT, ge=1, le=_MAX_PAGINATION_LIMIT),
    db: AsyncSession = Depends(get_async_db),
    control: Control = Depends(_authorize_control_read),
) -> ListControlVersionsResponse:
    """List control versions ordered newest-first using cursor-based pagination."""
    page = await ControlService(db).list_versions(
        control_id,
        namespace_key=control.namespace_key,
        cursor=cursor,
        limit=limit,
        include_project_controls=not control.is_global,
    )

    return ListControlVersionsResponse(
        versions=[
            ControlVersionSummary(
                version_num=version.version_num,
                event_type=version.event_type,
                note=version.note,
                created_at=version.created_at.isoformat(),
            )
            for version in page.versions
        ],
        pagination=PaginationInfo(
            limit=limit,
            total=page.total,
            next_cursor=page.next_cursor,
            has_more=page.has_more,
        ),
    )


@router.get(
    "/{control_id}/versions/{version_num}",
    response_model=GetControlVersionResponse,
    summary="Get a specific control version",
    response_description="Full control version snapshot",
)
async def get_control_version(
    control_id: int,
    version_num: int,
    db: AsyncSession = Depends(get_async_db),
    control: Control = Depends(_authorize_control_read),
) -> GetControlVersionResponse:
    """Return a specific control version, including its raw persisted snapshot."""
    version = await ControlService(db).get_version_or_404(
        control_id,
        version_num,
        namespace_key=control.namespace_key,
        include_project_controls=not control.is_global,
    )
    return GetControlVersionResponse(
        version_num=version.version_num,
        event_type=version.event_type,
        note=version.note,
        created_at=version.created_at.isoformat(),
        snapshot=version.snapshot,
    )


@router.put(
    "/{control_id}/data",
    response_model=SetControlDataResponse,
    summary="Update control configuration data",
    response_description="Success confirmation",
)
async def set_control_data(
    control_id: int,
    request: SetControlDataRequest,
    db: AsyncSession = Depends(get_async_db),
    control: Control = Depends(_authorize_control_update),
) -> SetControlDataResponse:
    """
    Update the configuration data for a control.

    This replaces the entire data payload. The data is validated against
    the ControlDefinition schema.

    Args:
        control_id: ID of the control
        request: New control data (replaces existing)
        db: Database session (injected)

    Returns:
        SetControlDataResponse with success flag

    Raises:
        HTTPException 404: Control not found
        HTTPException 500: Database error during update
    """
    control_service = ControlService(db)
    control_def = await _materialize_control_input(
        request.data,
        db=db,
        namespace_key=control.namespace_key,
        current_payload=control.data,
        control_id=control_id,
    )

    control_service.replace_control_data(
        control,
        data=_serialize_control_data(control_def),
    )
    control_name = control.name
    try:
        await control_service.create_version(
            control,
            event_type="updated",
            note="Edited",
        )
        await db.commit()
    except Exception:
        await db.rollback()
        _logger.error(
            f"Failed to update data for control '{control_name}' ({control_id})",
            exc_info=True,
        )
        raise DatabaseError(
            detail=f"Failed to update data for control '{control_name}': database error",
            resource="Control",
            operation="update data",
        )
    return SetControlDataResponse(success=True)


@router.post(
    "/validate",
    response_model=ValidateControlDataResponse,
    summary="Validate control configuration",
    response_description="Validation result",
)
# Validation uses the authoring path, so require create access.
async def validate_control_data(
    request: ValidateControlDataRequest,
    db: AsyncSession = Depends(get_async_db),
    principal: Principal = Depends(require_operation(Operation.CONTROLS_CREATE)),
) -> ValidateControlDataResponse:
    """
    Validate control configuration data without saving it.

    Args:
        request: Control configuration data to validate
        db: Database session (injected)

    Returns:
        ValidateControlDataResponse with success=True if valid
    """
    # Validate mirrors create: complete template values trigger a full render,
    # incomplete values validate structure only (matching unrendered create).
    await _materialize_control_input(
        request.data,
        db=db,
        namespace_key=principal.namespace_key,
    )
    return ValidateControlDataResponse(success=True)


@router.get(
    "",
    response_model=ListControlsResponse,
    summary="List all controls",
    response_description="Paginated list of controls",
)
async def list_controls(
    http_request: Request,
    cursor: int | None = Query(None, description="Control ID to start after"),
    limit: int = Query(_DEFAULT_PAGINATION_LIMIT, ge=1, le=_MAX_PAGINATION_LIMIT),
    name: str | None = Query(None, description="Filter by name (partial, case-insensitive)"),
    enabled: bool | None = Query(None, description="Filter by enabled status"),
    template_backed: bool | None = Query(
        None,
        description="Filter by whether the control is template-backed",
    ),
    cloned: bool | None = Query(
        None,
        description="Filter by whether the control was cloned from another control",
    ),
    step_type: str | None = Query(
        None, description="Filter by step type (built-ins: 'tool', 'llm')"
    ),
    stage: str | None = Query(None, description="Filter by stage ('pre' or 'post')"),
    execution: str | None = Query(None, description="Filter by execution ('server' or 'sdk')"),
    tag: str | None = Query(None, description="Filter by tag"),
    include_attachments: bool = Query(
        False,
        description=(
            "When true, include direct agent associations, policy associations, "
            "and, when target filters are supplied, target bindings for each "
            "listed control."
        ),
    ),
    eligible_for_target: bool = Query(
        False,
        description="Include eligible unattached controls for the specified stream.",
    ),
    attachment_target_type: str | None = Query(
        None,
        min_length=1,
        max_length=255,
        pattern=r"\S",
        description=(
            "Optional target_type filter applied to the returned controls and "
            "expanded target bindings. "
            "Only used when include_attachments=true."
        ),
    ),
    attachment_target_id: str | None = Query(
        None,
        min_length=1,
        max_length=255,
        pattern=r"\S",
        description=(
            "Optional target_id filter applied to the returned controls and "
            "expanded target bindings. "
            "Only used when include_attachments=true."
        ),
    ),
    db: AsyncSession = Depends(get_async_db),
    principal: Principal | None = Depends(_catalog_org_principal),
    target_principal: Principal | None = Depends(_optional_attachment_target_principal),
) -> ListControlsResponse:
    """
    List all controls with optional filtering and cursor-based pagination.

    Controls are returned ordered by ID descending (newest first).

    Args:
        cursor: ID of the last control from the previous page (for pagination)
        limit: Maximum number of controls to return (default 20, max 100)
        name: Optional filter by name (partial, case-insensitive match)
        enabled: Optional filter by enabled status
        template_backed: Optional filter by whether the control is template-backed
        cloned: Optional filter by whether the control was cloned from another control
        step_type: Optional filter by step type (built-ins: 'tool', 'llm')
        stage: Optional filter by stage ('pre' or 'post')
        execution: Optional filter by execution ('server' or 'sdk')
        tag: Optional filter by tag
        include_attachments: Whether to include attachment details for listed controls
        attachment_target_type: Optional target binding type filter for controls and
            attachments
        attachment_target_id: Optional target binding ID filter for controls and
            attachments
        db: Database session (injected)

    Returns:
        ListControlsResponse with control summaries and pagination info

    Example:
        GET /controls?limit=10&enabled=true&step_type=tool
    """
    rollout_enabled = project_controls_enabled(principal, target_principal)
    eligible_for_target = eligible_for_target and rollout_enabled
    if not rollout_enabled and principal is None:
        # A target reader may reach this endpoint while Orbit has the flag off
        # or its registry predates the flag. Re-run the legacy controls.read
        # authorization before returning the organization-wide catalog.
        principal = await get_authorizer(Operation.CONTROLS_READ).authorize(
            http_request, Operation.CONTROLS_READ
        )
    _validate_attachment_filters(
        include_attachments=include_attachments or eligible_for_target,
        attachment_target_type=attachment_target_type,
        attachment_target_id=attachment_target_id,
    )
    if eligible_for_target:
        if target_principal is None:
            raise APIValidationError(
                error_code=ErrorCode.VALIDATION_ERROR,
                detail="A stream target is required for the eligible control catalog.",
            )
        if target_principal.project_id is None:
            raise ForbiddenError(
                error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                detail="The authorization provider did not resolve the stream project.",
            )
    if target_principal is not None and principal is not None:
        _ensure_same_namespace_authorization(
            principal,
            target_principal,
            detail=(
                "Control and target-binding read authorization resolved "
                "to different namespaces."
            ),
            hint=(
                "Use credentials that grant control read and target-binding read "
                "in the same namespace."
            ),
        )

    control_service = ControlService(db)
    namespace_principal = target_principal if eligible_for_target else principal
    assert namespace_principal is not None  # the corresponding authorization succeeded
    namespace_key = namespace_principal.namespace_key
    filter_by_attachment = not eligible_for_target and target_principal is not None and (
        attachment_target_type is not None or attachment_target_id is not None
    )
    page = await control_service.list_controls_page(
        namespace_key=namespace_key,
        cursor=cursor,
        limit=limit,
        name=name,
        enabled=enabled,
        template_backed=template_backed,
        cloned=cloned,
        step_type=step_type,
        stage=stage,
        execution=execution,
        tag=tag,
        attachment_target_type=attachment_target_type if filter_by_attachment else None,
        attachment_target_id=attachment_target_id if filter_by_attachment else None,
        catalog_project_id=(
            target_principal.project_id if eligible_for_target and target_principal else None
        ),
        include_global=principal is not None,
    )
    usage_by_control_id = (
        {}
        if eligible_for_target
        else await control_service.list_control_usage(
            [control.id for control in page.controls], namespace_key=namespace_key
        )
    )
    attachments_by_control_id = (
        await control_service.list_control_attachments(
            [control.id for control in page.controls],
            namespace_key=namespace_key,
            target_type=attachment_target_type,
            target_id=attachment_target_id,
            include_targets=target_principal is not None,
            include_direct=not eligible_for_target,
        )
        if include_attachments
        else {}
    )

    # Build summaries (filtering already done at DB level)
    summaries: list[ControlSummary] = []
    for ctrl in page.controls:
        # Extract summary fields from JSONB data
        data = ctrl.data or {}
        scope = data.get("scope") or {}
        usage = usage_by_control_id.get(ctrl.id)
        attachments = attachments_by_control_id.get(ctrl.id)
        summaries.append(
            ControlSummary(
                id=ctrl.id,
                name=ctrl.name,
                is_global=ctrl.is_global if eligible_for_target else None,
                cloned_from_control_id=ctrl.cloned_from_control_id,
                description=(
                    data.get("description")
                    or (data.get("template") or {}).get("description")
                ),
                enabled=data.get("enabled", True),
                execution=data.get("execution"),
                action=data.get("action"),
                step_types=scope.get("step_types"),
                stages=scope.get("stages"),
                tags=data.get("tags", []),
                template_backed="template" in data,
                template_rendered=(
                    "condition" in data if "template" in data else None
                ),
                used_by_agent=(
                    AgentRef(agent_name=usage.representative_agent_name)
                    if usage is not None and usage.representative_agent_name is not None
                    else None
                ),
                used_by_agents_count=usage.used_by_agents_count if usage is not None else 0,
                attachments=(
                    ControlAttachments(
                        agents=[
                            AgentRef(agent_name=agent_name)
                            for agent_name in attachments.agent_names
                        ],
                        policies=[
                            PolicyRef(policy_id=policy_id)
                            for policy_id in attachments.policy_ids
                        ],
                        targets=[
                            TargetAttachmentRef(
                                binding_id=target.binding_id,
                                target_type=target.target_type,
                                target_id=target.target_id,
                                enabled=target.enabled,
                            )
                            for target in attachments.targets
                        ],
                        targets_total=attachments.targets_total,
                        targets_truncated=attachments.targets_truncated,
                    )
                    if attachments is not None
                    else None
                ),
            )
        )

    return ListControlsResponse(
        controls=summaries,
        pagination=PaginationInfo(
            limit=limit,
            total=page.total,
            next_cursor=page.next_cursor,
            has_more=page.has_more,
        ),
    )


@router.delete(
    "/{control_id}",
    response_model=DeleteControlResponse,
    summary="Delete a control",
    response_description="Deletion confirmation with dissociation info",
)
async def delete_control(
    control_id: int,
    force: bool = Query(
        False,
        description="If true, dissociate from all policy/agent links before deleting. "
        "If false, fail if control is associated with any policy or agent.",
    ),
    db: AsyncSession = Depends(get_async_db),
    control: Control = Depends(_authorize_control_delete),
) -> DeleteControlResponse:
    """
    Delete a control by ID.

    By default, deletion fails if the control is associated with any policy or agent.
    Use force=true to automatically dissociate and delete.

    Args:
        control_id: ID of the control to delete
        force: If true, remove associations before deleting
        db: Database session (injected)

    Returns:
        DeleteControlResponse with success flag and dissociation details

    Raises:
        HTTPException 404: Control not found
        HTTPException 409: Control is in use (and force=false)
        HTTPException 500: Database error during deletion
    """
    control_service = ControlService(db)
    bindings_service = ControlBindingsService(db)
    namespace_key = control.namespace_key

    associations = await control_service.list_control_associations(
        control_id, namespace_key=namespace_key
    )
    associated_policy_ids = associations.policy_ids
    associated_agent_names = associations.agent_names
    target_binding_ids = await bindings_service.list_binding_ids_for_control(
        namespace_key=namespace_key, control_id=control_id
    )

    if (
        associated_policy_ids
        or associated_agent_names
        or target_binding_ids
    ) and not force:
        errors = [
            ValidationErrorItem(
                resource="Policy",
                field="controls",
                code="control_in_use",
                message=f"Control is associated with policy ID {pid}",
                value=pid,
            )
            for pid in associated_policy_ids
        ] + [
            ValidationErrorItem(
                resource="Agent",
                field="controls",
                code="control_in_use",
                message=f"Control is directly associated with agent '{agent_name}'",
                value=agent_name,
            )
            for agent_name in associated_agent_names
        ] + [
            ValidationErrorItem(
                resource="ControlBinding",
                field="control_id",
                code="control_in_use",
                message=f"Control is attached to a target via binding ID {bid}",
                value=bid,
            )
            for bid in target_binding_ids
        ]
        raise ConflictError(
            error_code=ErrorCode.CONTROL_IN_USE,
            detail=(
                f"Control '{control.name}' is associated with "
                f"{len(associated_policy_ids)} policy/policies, "
                f"{len(associated_agent_names)} agent(s), and "
                f"{len(target_binding_ids)} target binding(s)"
            ),
            resource="Control",
            resource_id=control.name,
            hint=(
                "Use force=true to dissociate and delete, or remove associations "
                "and target bindings manually first."
            ),
            errors=errors,
        )

    # Remove associations if force=true.
    dissociated_from_policies: list[int] = []
    dissociated_from_agents: list[str] = []
    if associated_policy_ids or associated_agent_names:
        dissociated = await control_service.remove_all_control_associations(
            control_id, namespace_key=namespace_key
        )
        dissociated_from_policies = dissociated.policy_ids
        dissociated_from_agents = dissociated.agent_names
    detached_target_bindings: list[int] = []
    if target_binding_ids:
        detached_target_bindings = await bindings_service.delete_bindings_for_control(
            namespace_key=namespace_key, control_id=control_id
        )
    if dissociated_from_policies or dissociated_from_agents or detached_target_bindings:
        _logger.info(
            "Dissociated control '%s' (%s) from %s policy/policies, %s agent(s), "
            "and %s target binding(s)",
            control.name,
            control_id,
            len(dissociated_from_policies),
            len(dissociated_from_agents),
            len(detached_target_bindings),
        )

    # Tombstone the control so backfilled version history remains referentially intact.
    control_service.mark_control_deleted(control, deleted_at=dt.datetime.now(dt.UTC))
    control_name = control.name
    try:
        await control_service.create_version(
            control,
            event_type="deleted",
            note="Deleted",
        )
        await db.commit()
        _logger.info("Soft-deleted control '%s' (%s)", control.name, control_id)
    except Exception:
        await db.rollback()
        _logger.error(
            f"Failed to soft-delete control '{control_name}' ({control_id})",
            exc_info=True,
        )
        raise DatabaseError(
            detail=f"Failed to delete control '{control_name}': database error",
            resource="Control",
            operation="delete",
        )

    return DeleteControlResponse(
        success=True,
        dissociated_from=dissociated_from_policies,
        dissociated_from_policies=dissociated_from_policies,
        dissociated_from_agents=dissociated_from_agents,
        detached_target_bindings=detached_target_bindings,
    )


@router.patch(
    "/{control_id}",
    response_model=PatchControlResponse,
    summary="Update control metadata",
    response_description="Updated control information",
)
async def patch_control(
    control_id: int,
    request: PatchControlRequest,
    db: AsyncSession = Depends(get_async_db),
    control: Control = Depends(_authorize_control_update),
) -> PatchControlResponse:
    """
    Update control metadata (name and/or enabled status).

    This endpoint allows partial updates:
    - To rename: provide 'name' field
    - To enable/disable: provide 'enabled' field (updates the control's data)

    Args:
        control_id: ID of the control to update
        request: Fields to update (name, enabled)
        db: Database session (injected)

    Returns:
        PatchControlResponse with current control state

    Raises:
        HTTPException 404: Control not found
        HTTPException 409: New name conflicts with existing control
        HTTPException 422: Cannot update metadata for corrupted control data
        HTTPException 500: Database error during update
    """
    control_service = ControlService(db)
    namespace_key = control.namespace_key
    parsed_control = _parse_stored_control_data(
        control.data,
        control_name=control.name,
        control_id=control_id,
    )

    # Track if anything changed
    updated = False

    # Update name if provided
    if request.name is not None and request.name != control.name:
        # Check for name collision
        if await control_service.active_control_name_exists(
            request.name,
            namespace_key=namespace_key,
            exclude_control_id=control_id,
        ):
            raise ConflictError(
                error_code=ErrorCode.CONTROL_NAME_CONFLICT,
                detail=f"Control with name '{request.name}' already exists",
                resource="Control",
                resource_id=request.name,
                hint="Choose a different name or update the existing control.",
            )
        control_service.rename_control(control, name=request.name)
        updated = True

    # Update enabled status if provided
    current_enabled: bool | None = None
    if request.enabled is not None:
        if isinstance(parsed_control, UnrenderedTemplateControl):
            if request.enabled:
                raise APIValidationError(
                    error_code=ErrorCode.VALIDATION_ERROR,
                    detail=(
                        f"Cannot enable control '{control.name}': "
                        "unrendered template controls must be rendered first"
                    ),
                    resource="Control",
                    hint=(
                        "Provide complete parameter values via "
                        f"PUT /api/v1/controls/{control_id}/data "
                        "to render the template before enabling."
                    ),
                    errors=[
                        ValidationErrorItem(
                            resource="Control",
                            field="enabled",
                            code="unrendered_template_cannot_enable",
                            message=(
                                "Provide parameter values to render "
                                "the template before enabling."
                            ),
                        )
                    ],
                )
            # enabled=False on an unrendered template is a no-op (already false).
            current_enabled = False
        else:
            if parsed_control.enabled != request.enabled:
                control_service.set_control_enabled(control, enabled=request.enabled)
                updated = True
            current_enabled = request.enabled if updated else parsed_control.enabled
    else:
        current_enabled = parsed_control.enabled

    # Commit if anything changed
    if updated:
        attempted_control_name = control.name
        try:
            await control_service.create_version(
                control,
                event_type="updated",
                note="Edited",
            )
            await db.commit()
            _logger.info(f"Updated control '{control.name}' ({control_id})")
        except IntegrityError as exc:
            await db.rollback()
            if _is_control_name_conflict(exc):
                conflicting_name = request.name or control.name
                raise ConflictError(
                    error_code=ErrorCode.CONTROL_NAME_CONFLICT,
                    detail=f"Control with name '{conflicting_name}' already exists",
                    resource="Control",
                    resource_id=conflicting_name,
                    hint="Choose a different name or update the existing control.",
                )
            _logger.error(
                "Failed to update control '%s' (%s) due to integrity error",
                attempted_control_name,
                control_id,
                exc_info=True,
            )
            raise DatabaseError(
                detail=f"Failed to update control '{attempted_control_name}': database error",
                resource="Control",
                operation="update",
            )
        except Exception:
            await db.rollback()
            _logger.error(
                f"Failed to update control '{attempted_control_name}' ({control_id})",
                exc_info=True,
            )
            raise DatabaseError(
                detail=f"Failed to update control '{attempted_control_name}': database error",
                resource="Control",
                operation="update",
            )

    return PatchControlResponse(
        success=True,
        name=control.name,
        enabled=current_enabled,
    )
