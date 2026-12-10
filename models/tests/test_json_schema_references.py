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
        "https://example.com/schema.json",
        "file:///tmp/schema.json",
        "schemas/common.json",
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


@pytest.mark.parametrize("keyword", ["const", "default", "examples", "enum"])
@pytest.mark.parametrize("reference_keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
def test_registration_preserves_literal_reference_keys(
    keyword: str, reference_keyword: str
) -> None:
    # Given: literal data that resembles nested schema syntax
    literal = {
        reference_keyword: "https://example.com/schema",
        "properties": {"value": {reference_keyword: "https://example.com/schema"}},
    }
    payload = [literal] if keyword in {"examples", "enum"} else literal
    schema = {"properties": {"value": {keyword: payload}}}

    # When: registering a schema containing that data
    evaluator = EvaluatorSchema(name="custom", config_schema=schema)

    # Then: instance-valued keyword payloads are preserved
    assert evaluator.config_schema == schema


@pytest.mark.parametrize("reference_keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
@pytest.mark.parametrize(
    "path",
    [
        ("additionalItems",),
        ("additionalProperties",),
        ("contains",),
        ("contentSchema",),
        ("else",),
        ("if",),
        ("not",),
        ("propertyNames",),
        ("then",),
        ("unevaluatedItems",),
        ("unevaluatedProperties",),
        ("$defs", "unused"),
        ("definitions", "unused"),
        ("dependentSchemas", "value"),
        ("dependencies", "value"),
        ("patternProperties", "value"),
        ("properties", "value"),
        ("allOf", 0),
        ("anyOf", 0),
        ("oneOf", 0),
        ("prefixItems", 0),
        ("items", 0),
        ("items",),
    ],
)
def test_registration_checks_all_schema_positions(
    reference_keyword: str, path: tuple[str | int, ...]
) -> None:
    # Given: an actual reference at a schema-bearing position
    nested: object = {reference_keyword: "https://example.com/schema"}
    for segment in reversed(path):
        nested = [nested] if isinstance(segment, int) else {segment: nested}

    # When / Then: registration still rejects actual external references
    with pytest.raises(ValueError, match="Only in-document JSON Schema references"):
        EvaluatorSchema.model_validate({"name": "custom", "config_schema": nested})


def test_registration_distinguishes_dependency_forms() -> None:
    # Given: property dependencies followed by an actual schema dependency
    schema = {"dependencies": {"first": ["$ref", "https://example.com/schema"], "second": True}}

    # When: registering the schema
    evaluator = EvaluatorSchema(name="custom", config_schema=schema)

    # Then: property names are not treated as schema references
    assert evaluator.config_schema == schema


@pytest.mark.parametrize("use_local_reference", [False, True])
def test_registration_preserves_ordinary_and_local_schemas(use_local_reference: bool) -> None:
    # Given: the same property constraint inline or behind a local reference
    constraint = {"type": "integer", "minimum": 0}
    schema = {
        "$defs": {"value": constraint},
        "properties": {"value": {"$ref": "#/$defs/value"} if use_local_reference else constraint},
    }

    # When: registering an ordinary or local-reference schema
    evaluator = EvaluatorSchema(name="custom", config_schema=schema)

    # Then: its schema is preserved without rewriting
    assert evaluator.config_schema == schema


def test_registration_accepts_documented_user_id_reference() -> None:
    # Given: the documented in-document reference example
    schema = {
        "$defs": {"user_id": {"type": "string"}},
        "type": "object",
        "properties": {"user_id": {"$ref": "#/$defs/user_id"}},
    }

    # When: registering the schema
    evaluator = EvaluatorSchema(name="custom", config_schema=schema)

    # Then: the accepted example is preserved
    assert evaluator.config_schema == schema
