"""Registration rejects external references even in unused schema branches."""

import pytest
from agent_control_models.server import EvaluatorSchema


@pytest.mark.parametrize("keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
@pytest.mark.parametrize(
    "reference",
    [
        "http://127.0.0.1/private",
        "https://example.invalid/private",
        "file:///private/schema.json",
        "//example.invalid/schema",
        "other.json#/$defs/value",
        "/private/schema.json",
        "",
    ],
)
def test_registration_rejects_nonlocal_references(keyword: str, reference: str) -> None:
    # Given: an unused schema nested inside an array
    schema = {"anyOf": [{"type": "object"}, {"$defs": {"unused": {keyword: reference}}}]}

    # When / Then: schema ingestion rejects it without resolving anything
    with pytest.raises(ValueError, match="Only in-document JSON Schema references"):
        EvaluatorSchema(name="custom", config_schema=schema)


def test_registration_accepts_local_fragments() -> None:
    # Given: a schema with both a local pointer and a property named $ref
    schema = {
        "$defs": {"value": {"type": "integer"}},
        "properties": {"$ref": {"$ref": "#/$defs/value"}},
    }

    # When: registering it
    evaluator = EvaluatorSchema(name="custom", config_schema=schema)

    # Then: the local reference is preserved
    assert evaluator.config_schema == schema
