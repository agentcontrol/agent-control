"""Feature flags shared by Agent Control request and service boundaries."""

import os

_RESTRICT_ORG_CONTROL_WRITES_ENV = "GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES"


def project_controls_enabled(*principals: object | None) -> bool:
    """Return whether Phase 2 project-scoped controls are enabled.

    A missing flag or any value other than ``enabled`` disables the
    project-specific control behavior.
    """
    if os.getenv(_RESTRICT_ORG_CONTROL_WRITES_ENV, "").lower() != "enabled":
        return False

    # Orbit's auth grant reports whether its synced registry recognizes and
    # enables the flag. Treat missing metadata as disabled so a stale Orbit
    # flag registry cannot leave Agent Control in a partially enabled state.
    for principal in principals:
        if principal is None:
            continue
        extensions = getattr(principal, "extensions", None)
        if (
            not isinstance(extensions, dict)
            or extensions.get("project_controls_enabled") is not True
        ):
            return False
    return True
