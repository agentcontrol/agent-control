"""Security contracts for untrusted JSON evaluator schemas."""

from unittest.mock import Mock

import pytest
from agent_control_evaluators.json import JSONEvaluator, JSONEvaluatorConfig
from pydantic import ValidationError


@pytest.mark.parametrize("keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
@pytest.mark.parametrize(
    "reference",
    ["http://127.0.0.1/private", "https://example.invalid/private", "file:///private/schema"],
)
def test_json_config_rejects_external_references(
    monkeypatch: pytest.MonkeyPatch, keyword: str, reference: str
) -> None:
    # Given: a schema with an external reference in an unused branch
    io = Mock(side_effect=AssertionError("Unexpected external I/O"))
    monkeypatch.setattr("urllib.request.urlopen", io)
    monkeypatch.setattr("builtins.open", io)
    schema = {
        "definitions": {"unused": {"anyOf": [{keyword: reference}]}},
        "type": "object",
    }

    # When: validating evaluator config
    with pytest.raises(ValidationError, match="Only in-document JSON Schema references"):
        JSONEvaluatorConfig(json_schema=schema)

    # Then: no network/file read occurred
    io.assert_not_called()


def test_evaluator_rechecks_unvalidated_config() -> None:
    # Given: model_construct intentionally bypasses the public config validator
    config = JSONEvaluatorConfig.model_construct(
        json_schema={"properties": {"value": {"$ref": "file:///private/schema"}}}
    )

    # When / Then: evaluator construction also rejects the unsafe schema
    with pytest.raises(ValueError, match="Only in-document JSON Schema references"):
        JSONEvaluator(config)


@pytest.mark.asyncio
async def test_local_fragments_work_without_exposing_validation_values() -> None:
    # Given: a local reference to a schema containing a private enum value
    schema = {
        "definitions": {"value": {"enum": ["PRIVATE_SCHEMA_VALUE"]}},
        "properties": {"value": {"$ref": "#/definitions/value"}},
    }
    evaluator = JSONEvaluator(JSONEvaluatorConfig(json_schema=schema))

    # When: validating both matching and mismatching values
    valid = await evaluator.evaluate({"value": "PRIVATE_SCHEMA_VALUE"})
    invalid = await evaluator.evaluate({"value": "PRIVATE_INSTANCE_VALUE"})

    # Then: local refs validate and failures disclose neither value
    assert valid.matched is False
    assert invalid.matched is True
    assert invalid.message == "Schema validation failed"
    assert invalid.metadata == {"error_count": 1}
    assert "PRIVATE_" not in invalid.model_dump_json()


@pytest.mark.parametrize(
    "reference",
    ["http://127.0.0.1/private", "https://example.invalid/private", "file:///private/schema"],
)
@pytest.mark.asyncio
async def test_validator_itself_never_retrieves(
    monkeypatch: pytest.MonkeyPatch, reference: str
) -> None:
    # Given: bypass the schema guard internally to exercise the independent registry defense
    monkeypatch.setattr(
        JSONEvaluatorConfig, "validate_json_schema", staticmethod(lambda schema: schema)
    )
    io = Mock(side_effect=AssertionError("Unexpected external I/O"))
    monkeypatch.setattr("urllib.request.urlopen", io)
    monkeypatch.setattr("builtins.open", io)
    config = JSONEvaluatorConfig.model_construct(json_schema={"$ref": reference})
    evaluator = JSONEvaluator(config)

    # When: resolution reaches the validator's offline registry
    result = await evaluator.evaluate({"value": "PRIVATE_INSTANCE_VALUE"})

    # Then: it reports an infrastructure error without retrieving or leaking data
    assert result.matched is False
    assert result.error == "JSON Schema reference resolution failed"
    assert reference not in result.model_dump_json()
    assert "PRIVATE_" not in result.model_dump_json()
    io.assert_not_called()


@pytest.mark.asyncio
async def test_evaluator_owns_schema_snapshot() -> None:
    # Given: a mutable config retained by the caller
    config = JSONEvaluatorConfig(json_schema={"type": "object"})
    evaluator = JSONEvaluator(config)
    assert config.json_schema is not None
    config.json_schema["$ref"] = "file:///private/schema"

    # When: evaluating after the caller mutates its schema
    result = await evaluator.evaluate({})

    # Then: the validated snapshot is still used
    assert result.matched is False
    assert result.error is None


@pytest.mark.parametrize("keyword", ["const", "default", "examples", "enum"])
@pytest.mark.parametrize("reference_keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
@pytest.mark.asyncio
async def test_literal_reference_keys_are_valid_data(
    monkeypatch: pytest.MonkeyPatch, keyword: str, reference_keyword: str
) -> None:
    # Given: a literal object containing both reference-looking and schema-looking keys
    literal = {
        reference_keyword: "https://example.com/schema",
        "properties": {"value": {reference_keyword: "file:///private/schema"}},
    }
    payload = [literal] if keyword in {"examples", "enum"} else literal
    schema = {"type": "object", "properties": {"value": {keyword: payload}}}
    io = Mock(side_effect=AssertionError("Unexpected external I/O"))
    monkeypatch.setattr("urllib.request.urlopen", io)
    monkeypatch.setattr("builtins.open", io)

    # When: constructing and running the evaluator through its public config
    evaluator = JSONEvaluator(JSONEvaluatorConfig(json_schema=schema))
    result = await evaluator.evaluate({"value": literal})

    # Then: literal reference keys do not cause rejection or retrieval
    assert result.matched is False
    assert result.error is None
    io.assert_not_called()


@pytest.mark.asyncio
async def test_local_pointer_into_literal_data_cannot_enable_retrieval(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given: a local ref targets data that the validator can interpret as a schema
    schema = {"$ref": "#/default", "default": {"$ref": "https://example.com/schema"}}
    io = Mock(side_effect=AssertionError("Unexpected external I/O"))
    monkeypatch.setattr("urllib.request.urlopen", io)
    monkeypatch.setattr("builtins.open", io)
    evaluator = JSONEvaluator(JSONEvaluatorConfig(json_schema=schema))

    # When: the validator follows the local pointer
    result = await evaluator.evaluate({})

    # Then: its offline registry blocks retrieval independently of the walker
    assert result.matched is False
    assert result.error == "JSON Schema reference resolution failed"
    assert "https://example.com/schema" not in result.model_dump_json()
    io.assert_not_called()


@pytest.mark.parametrize("use_local_reference", [False, True])
@pytest.mark.asyncio
async def test_ordinary_and_local_schemas_keep_validation_behavior(
    use_local_reference: bool,
) -> None:
    # Given: the same constraint inline or behind a supported local reference
    constraint = {"type": "integer", "minimum": 0, "title": "PRIVATE_SCHEMA_TITLE"}
    schema = {
        "$id": "https://example.invalid/PRIVATE_SCHEMA_ID",
        "definitions": {"value": constraint},
        "properties": {
            "value": {"$ref": "#/definitions/value"} if use_local_reference else constraint
        },
    }
    evaluator = JSONEvaluator(JSONEvaluatorConfig(json_schema=schema))

    # When: validating compatible and incompatible input
    valid = await evaluator.evaluate({"value": 42})
    invalid = await evaluator.evaluate({"value": "PRIVATE_INSTANCE_VALUE"})

    # Then: match behavior is unchanged and validation errors remain generic
    assert valid.matched is False
    assert valid.error is None
    assert invalid.matched is True
    assert invalid.message == "Schema validation failed"
    assert invalid.metadata == {"error_count": 1}
    assert "PRIVATE_" not in invalid.model_dump_json()
    assert "https://example.invalid/" not in invalid.model_dump_json()


@pytest.mark.parametrize(
    "reference",
    ["https://example.com/schema.json", "file:///tmp/schema.json", "schemas/common.json"],
)
def test_documented_external_reference_configs_fail_without_retrieval(
    monkeypatch: pytest.MonkeyPatch, reference: str
) -> None:
    # Given: one of the documented rejected json_schema configurations
    io = Mock(side_effect=AssertionError("Unexpected external retrieval"))
    monkeypatch.setattr("urllib.request.urlopen", io)
    monkeypatch.setattr("builtins.open", io)

    # When: validating the exact example through the public config model
    with pytest.raises(ValidationError) as exc:
        JSONEvaluatorConfig(json_schema={"$ref": reference})

    # Then: the validation message is generic and no retrieval occurred
    assert [error["msg"] for error in exc.value.errors()] == [
        "Value error, Only in-document JSON Schema references are supported"
    ]
    io.assert_not_called()


@pytest.mark.asyncio
async def test_documented_user_id_reference_validates_without_retrieval(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given: the exact documented local-reference schema
    schema = {
        "$defs": {"user_id": {"type": "string"}},
        "type": "object",
        "properties": {"user_id": {"$ref": "#/$defs/user_id"}},
    }
    io = Mock(side_effect=AssertionError("Unexpected external retrieval"))
    monkeypatch.setattr("urllib.request.urlopen", io)
    monkeypatch.setattr("builtins.open", io)

    # When: constructing the builtin evaluator and validating a matching object
    evaluator = JSONEvaluator(JSONEvaluatorConfig(json_schema=schema))
    result = await evaluator.evaluate({"user_id": "user-42"})

    # Then: config and data validation succeed using only in-document resources
    assert result.matched is False
    assert result.error is None
    io.assert_not_called()
