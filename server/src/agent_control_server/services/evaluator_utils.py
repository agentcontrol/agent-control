"""Utilities for working with evaluator references.

Evaluator Type Name Formats:
    - Built-in: "regex", "list", "json", "sql"
    - External: "galileo.luna", "nvidia.nemo" (dot separator)
    - Agent-scoped: "my-agent:pii-detector" (colon separator)

The key distinction is:
    - Built-in and external evaluators are global (available to all agents)
    - Agent-scoped evaluators are custom implementations deployed with a specific agent
"""

import json
import logging
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Literal, NoReturn

from agent_control_models.json_schema import validate_local_schema_references
from jsonschema_rs import ValidationError, Validator, validator_for

_logger = logging.getLogger(__name__)


class ConfigSchemaValidationError(ValueError):
    """A config or its schema could not be validated safely."""


def _deny_schema_retrieval(uri: str) -> NoReturn:
    """Prevent all external retrieval, including HTTP and local files."""
    raise ValueError("External JSON Schema retrieval is disabled")


@dataclass
class ParsedEvaluatorRef:
    """Parsed evaluator reference with type information.

    Attributes:
        type: The evaluator category ("builtin", "external", or "agent")
        name: The full evaluator name (e.g., "regex", "galileo.luna", "my-agent:pii")
        namespace: For external evaluators, the provider name; for agent-scoped, the agent name
        local_name: The evaluator name without namespace prefix
    """

    type: Literal["builtin", "external", "agent"]
    name: str
    namespace: str | None
    local_name: str


def parse_evaluator_ref_full(evaluator_ref: str) -> ParsedEvaluatorRef:
    """Parse evaluator reference into structured form with type detection.

    Determines the evaluator type based on the name format:
    - Contains ":" → agent-scoped (split on first ":")
    - Contains "." → external (split on first ".")
    - Otherwise → built-in

    Args:
        evaluator_ref: Evaluator reference string

    Returns:
        ParsedEvaluatorRef with type, namespace, and local name

    Examples:
        >>> parse_evaluator_ref_full("regex")
        ParsedEvaluatorRef(type="builtin", name="regex", ...)

        >>> parse_evaluator_ref_full("galileo.luna")
        ParsedEvaluatorRef(type="external", namespace="galileo", ...)

        >>> parse_evaluator_ref_full("my-agent:pii-detector")
        ParsedEvaluatorRef(type="agent", namespace="my-agent", ...)
    """
    if ":" in evaluator_ref:
        # Agent-scoped: "my-agent:pii-detector"
        agent, local_name = evaluator_ref.split(":", 1)
        return ParsedEvaluatorRef(
            type="agent",
            name=evaluator_ref,
            namespace=agent,
            local_name=local_name,
        )
    elif "." in evaluator_ref:
        # External: "galileo.luna"
        provider, local_name = evaluator_ref.split(".", 1)
        return ParsedEvaluatorRef(
            type="external",
            name=evaluator_ref,
            namespace=provider,
            local_name=local_name,
        )
    else:
        # Built-in: "regex"
        return ParsedEvaluatorRef(
            type="builtin",
            name=evaluator_ref,
            namespace=None,
            local_name=evaluator_ref,
        )


def is_agent_scoped(evaluator_ref: str) -> bool:
    """Check if an evaluator reference is agent-scoped.

    Agent-scoped evaluators use the "agent:name" format and reference
    custom implementations deployed with a specific agent.

    Args:
        evaluator_ref: Evaluator reference string

    Returns:
        True if agent-scoped, False for built-in or external evaluators
    """
    return ":" in evaluator_ref


def _canonicalize_schema(schema: dict[str, Any]) -> str:
    """Return a canonical JSON string for a schema used as cache key."""
    return json.dumps(schema, sort_keys=True, separators=(",", ":"))


@lru_cache(maxsize=256)
def _get_compiled_validator(schema_json: str) -> Validator:
    """Compile and cache a validator for the given canonicalized schema."""
    schema = json.loads(schema_json)
    validate_local_schema_references(schema)
    return validator_for(schema, retriever=_deny_schema_retrieval)


def validate_config_against_schema(config: dict[str, Any], schema: dict[str, Any]) -> None:
    """Validate a config dict against a JSON Schema using jsonschema-rs.

    Compiles validators once per distinct schema and reuses them.

    Raises:
        ConfigSchemaValidationError: If the schema is unsafe/invalid or the config
            doesn't match it. The error never includes schema or config values.
    """
    if not schema:
        return  # Empty schema accepts anything

    schema_key = _canonicalize_schema(schema)
    try:
        validator = _get_compiled_validator(schema_key)
        validator.validate(config)
    except (ValueError, TypeError) as exc:
        # Exception text and tracebacks can contain config values, schemas or
        # referenced content. Log only a safe diagnostic category server-side.
        keyword = exc.kind.name if isinstance(exc, ValidationError) else None
        _logger.warning(
            "Evaluator config schema validation failed (type=%s, keyword=%s)",
            type(exc).__name__,
            keyword,
        )
        raise ConfigSchemaValidationError("Config schema validation failed") from None
