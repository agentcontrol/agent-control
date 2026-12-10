"""Shared restrictions for untrusted JSON Schemas."""

_REFERENCE_KEYWORDS = frozenset({"$ref", "$dynamicRef", "$recursiveRef"})
# Schema-bearing keywords across drafts 4, 6, 7, 2019-09 and 2020-12.
_SINGLE_SCHEMA_KEYWORDS = frozenset(
    {
        "additionalItems",
        "additionalProperties",
        "contains",
        "contentSchema",
        "else",
        "if",
        "not",
        "propertyNames",
        "then",
        "unevaluatedItems",
        "unevaluatedProperties",
    }
)
_SCHEMA_MAP_KEYWORDS = frozenset(
    {"$defs", "definitions", "dependentSchemas", "patternProperties", "properties", "dependencies"}
)
_SCHEMA_ARRAY_KEYWORDS = frozenset({"allOf", "anyOf", "oneOf", "prefixItems"})


def validate_local_schema_references(schema: object) -> None:
    """Reject references other than in-document ``#`` fragments.

    Inspect schema-bearing positions, including unused definitions, while leaving
    literal values in const, enum, default and examples untouched. Legacy items
    arrays and schema-valued dependencies are supported. Validators must also
    disable retrieval independently, including when a local pointer targets data
    outside these schema-bearing positions.

    Raises:
        ValueError: If a reference string does not start with ``#``.
    """
    pending = [schema]
    while pending:
        value = pending.pop()
        if not isinstance(value, dict):
            continue
        for key, child in value.items():
            if key in _REFERENCE_KEYWORDS and isinstance(child, str):
                if not child.startswith("#"):
                    raise ValueError("Only in-document JSON Schema references are supported")
            elif key in _SINGLE_SCHEMA_KEYWORDS:
                pending.append(child)
            elif key in _SCHEMA_MAP_KEYWORDS and isinstance(child, dict):
                # Dependency arrays contain property names, not schemas. They
                # are skipped by the dict check when popped from the worklist.
                pending.extend(child.values())
            elif key in _SCHEMA_ARRAY_KEYWORDS and isinstance(child, list):
                pending.extend(child)
            elif key == "items":
                if isinstance(child, list):
                    pending.extend(child)
                else:
                    pending.append(child)
