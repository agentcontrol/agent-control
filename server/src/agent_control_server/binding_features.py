"""Deployment flag for the stream binding rollout."""

import os

from agent_control_models.errors import ErrorCode
from agent_control_models.server import BindingStepNameFilter

from .errors import BadRequestError

_ROLLOUT_FLAG_ENV = "GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES"


def binding_filters_enabled() -> bool:
    return os.getenv(_ROLLOUT_FLAG_ENV) == "enabled"


def validate_binding_write(
    request: BindingStepNameFilter, *, enabled: bool | None
) -> BindingStepNameFilter | None:
    """Validate the write against the rollout mode and return its supplied filter."""
    rollout_enabled = binding_filters_enabled()
    if rollout_enabled and enabled is False:
        raise BadRequestError(
            error_code=ErrorCode.VALIDATION_ERROR,
            detail="Disabling a control binding is not supported.",
            hint="Detach the binding with POST /api/v1/control-bindings/by-key:delete.",
        )

    step_filter = request.supplied_filter()
    if step_filter is not None and not rollout_enabled:
        raise BadRequestError(
            error_code=ErrorCode.VALIDATION_ERROR,
            detail="Binding step name edits are disabled.",
        )
    return step_filter
