"""Phase 1 rollout decisions from the trusted upstream principal."""

from agent_control_models.errors import ErrorCode
from agent_control_models.server import BindingStepNameFilter

from .auth_framework import Principal
from .errors import BadRequestError


def binding_filters_enabled(principal: Principal | None) -> bool:
    return (
        principal is not None
        and principal.extensions is not None
        and principal.extensions.get("restrict_org_control_writes") is True
    )


def binding_filter_for_write(
    principal: Principal, request: BindingStepNameFilter
) -> BindingStepNameFilter | None:
    step_filter = request.supplied_filter()
    if step_filter is not None and not binding_filters_enabled(principal):
        raise BadRequestError(
            error_code=ErrorCode.VALIDATION_ERROR,
            detail="Binding step name edits are disabled.",
        )
    return step_filter
