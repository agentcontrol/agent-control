"""Deployment flag for the stream binding rollout."""

import os

from agent_control_models.errors import ErrorCode
from agent_control_models.server import BindingStepNameFilter

from .errors import BadRequestError

_ROLLOUT_FLAG_ENV = "GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES"


def binding_filters_enabled() -> bool:
    return os.getenv(_ROLLOUT_FLAG_ENV) == "enabled"


def binding_filter_for_write(request: BindingStepNameFilter) -> BindingStepNameFilter | None:
    step_filter = request.supplied_filter()
    if step_filter is not None and not binding_filters_enabled():
        raise BadRequestError(
            error_code=ErrorCode.VALIDATION_ERROR,
            detail="Binding step name edits are disabled.",
        )
    return step_filter
