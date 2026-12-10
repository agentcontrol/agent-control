"""Shared restrictions for untrusted JSON Schemas."""

_REFERENCE_KEYWORDS = frozenset({"$ref", "$dynamicRef", "$recursiveRef"})


def validate_local_schema_references(schema: object) -> None:
    """Reject references other than in-document ``#`` fragments.

    Inspect every nested object, including unused definitions and annotations:
    a local JSON Pointer can make any of them a reference target. Validator
    retrieval must also be disabled independently as defense in depth.

    Raises:
        ValueError: If a reference string does not start with ``#``.
    """
    pending = [schema]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            for key, child in value.items():
                if key in _REFERENCE_KEYWORDS and isinstance(child, str):
                    if not child.startswith("#"):
                        raise ValueError("Only in-document JSON Schema references are supported")
                pending.append(child)
        elif isinstance(value, list):
            pending.extend(value)
