"""Schema registration, offline validation and public error regression tests."""

from collections.abc import Callable
from copy import deepcopy
from typing import Any
from unittest.mock import Mock
from uuid import uuid4

import pytest
from agent_control_server.services import evaluator_utils
from agent_control_server.services.evaluator_utils import (
    ConfigSchemaValidationError,
    validate_config_against_schema,
)
from fastapi.testclient import TestClient
from jsonschema_rs import Validator, validator_for

from .utils import VALID_CONTROL_PAYLOAD


@pytest.mark.parametrize("keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
@pytest.mark.parametrize(
    "reference",
    ["http://127.0.0.1/private", "https://example.invalid/private", "file:///private/schema"],
)
def test_registration_rejects_external_schema(
    client: TestClient, keyword: str, reference: str
) -> None:
    # Given: a schema supplied via the public agent registration endpoint
    payload = {
        "agent": {"agent_name": f"schema-agent-{uuid4().hex[:12]}"},
        "evaluators": [
            {
                "name": "custom",
                "config_schema": {
                    "title": "PRIVATE_SCHEMA_TITLE",
                    "default": {"value": "PRIVATE_INSTANCE_VALUE"},
                    "properties": {"value": {"anyOf": [{keyword: reference}]}},
                },
            }
        ],
    }

    # When: registering an evaluator
    response = client.post("/api/v1/agents/initAgent", json=payload)

    # Then: it is rejected at ingestion
    assert response.status_code == 422
    assert "Only in-document JSON Schema references" in response.text
    assert "PRIVATE_" not in response.text
    assert reference not in response.text


@pytest.mark.parametrize(
    "reference",
    ["http://127.0.0.1/private", "https://example.invalid/private", "file:///private/schema"],
)
@pytest.mark.parametrize("keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
def test_validation_rejects_external_schema_without_compiling(
    monkeypatch: pytest.MonkeyPatch, reference: str, keyword: str
) -> None:
    # Given: call the validation boundary directly to model a stored/unvalidated schema
    compile_schema = Mock(side_effect=AssertionError("Unsafe schema reached compiler"))
    monkeypatch.setattr(evaluator_utils, "validator_for", compile_schema)

    # When: validating a schema that bypassed ingestion
    with pytest.raises(ConfigSchemaValidationError, match="^Config schema validation failed$"):
        validate_config_against_schema(
            {}, {"dependencies": {"first": ["other"], "second": {"allOf": [{keyword: reference}]}}}
        )

    # Then: rejection occurs before any validator retrieval is possible
    compile_schema.assert_not_called()


@pytest.mark.parametrize(
    "reference",
    ["http://127.0.0.1/private", "https://example.invalid/private", "file:///private/schema"],
)
def test_rust_validator_retriever_is_fail_closed(
    monkeypatch: pytest.MonkeyPatch, reference: str
) -> None:
    # Given: internally bypass the schema guard to exercise the real Rust retriever.
    # Check its presence BEFORE compilation so a regression cannot perform native I/O.
    monkeypatch.setattr(evaluator_utils, "validate_local_schema_references", lambda schema: None)
    retrieval = Mock(wraps=evaluator_utils._deny_schema_retrieval)

    def compile_offline(schema: dict[str, Any], *, retriever: Callable[[str], Any]) -> Validator:
        assert retriever is evaluator_utils._deny_schema_retrieval
        return validator_for(schema, retriever=retrieval)

    monkeypatch.setattr(evaluator_utils, "validator_for", compile_offline)

    # When: the real Rust validator attempts to resolve a reference
    with pytest.raises(ConfigSchemaValidationError, match="^Config schema validation failed$"):
        validate_config_against_schema({}, {"$ref": reference})

    # Then: the deny retriever was invoked, with no default retrieval fallback
    retrieval.assert_called()


def test_local_reference_validation_and_safe_diagnostics(caplog: pytest.LogCaptureFixture) -> None:
    # Given: a schema with an in-document ref and private schema/instance values
    schema = {
        "$defs": {"value": {"enum": ["PRIVATE_SCHEMA_VALUE"]}},
        "properties": {"value": {"$ref": "#/$defs/value"}},
    }
    validate_config_against_schema({"value": "PRIVATE_SCHEMA_VALUE"}, schema)

    # When: the instance does not match the local referenced schema
    with pytest.raises(ConfigSchemaValidationError) as exc:
        validate_config_against_schema({"value": "PRIVATE_INSTANCE_VALUE"}, schema)

    # Then: errors and server diagnostics exclude values
    assert str(exc.value) == "Config schema validation failed"
    assert "PRIVATE_" not in caplog.text
    assert "keyword=enum" in caplog.text


def test_agent_and_control_errors_do_not_expose_validator_details(client: TestClient) -> None:
    # Given: a custom evaluator, control and policy created through public APIs
    name = f"schema-agent-{uuid4().hex[:12]}"
    schema = {
        "$id": "https://example.invalid/PRIVATE_SCHEMA_ID",
        "type": "object",
        "properties": {"value": {"enum": ["PRIVATE_SCHEMA_VALUE"]}},
    }
    response = client.post(
        "/api/v1/agents/initAgent",
        json={
            "agent": {"agent_name": name},
            "evaluators": [{"name": "custom", "config_schema": schema}],
        },
    )
    assert response.status_code == 200, response.text
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    data["condition"]["evaluator"] = {
        "name": f"{name}:custom",
        "config": {"value": "PRIVATE_INSTANCE_VALUE"},
    }

    # When: creating a control with invalid evaluator config
    invalid = client.put(
        "/api/v1/controls", json={"name": f"control-{uuid4().hex[:12]}", "data": data}
    )

    # Then: config failure contains no schema/instance details
    assert invalid.status_code == 422, invalid.text
    assert "PRIVATE_" not in invalid.text
    assert "https://example.invalid/" not in invalid.text

    # Given: a valid control attached to a policy
    data["condition"]["evaluator"]["config"] = {"value": "PRIVATE_SCHEMA_VALUE"}
    control = client.put(
        "/api/v1/controls", json={"name": f"control-{uuid4().hex[:12]}", "data": data}
    )
    assert control.status_code == 200, control.text
    policy = client.put("/api/v1/policies", json={"name": f"policy-{uuid4().hex[:12]}"})
    assert policy.status_code == 200, policy.text
    policy_id = policy.json()["policy_id"]
    attached = client.post(f"/api/v1/policies/{policy_id}/controls/{control.json()['control_id']}")
    assert attached.status_code == 200, attached.text
    # Change schema via overwrite so the existing control config no longer matches.
    updated = client.post(
        "/api/v1/agents/initAgent",
        json={
            "agent": {"agent_name": name},
            "conflict_mode": "overwrite",
            "evaluators": [{"name": "custom", "config_schema": {"not": schema}}],
        },
    )
    assert updated.status_code == 200, updated.text

    # When: the agents endpoint validates the policy's control against the new schema
    invalid_policy = client.post(f"/api/v1/agents/{name}/policy/{policy_id}")

    # Then: the agents error does not include validator exception text
    assert invalid_policy.status_code == 400, invalid_policy.text
    assert "invalid config" in invalid_policy.text.lower()
    assert "PRIVATE_" not in invalid_policy.text
    assert "https://example.invalid/" not in invalid_policy.text


@pytest.mark.parametrize("keyword", ["const", "default", "examples", "enum"])
@pytest.mark.parametrize("reference_keyword", ["$ref", "$dynamicRef", "$recursiveRef"])
def test_server_accepts_literal_reference_keys(
    client: TestClient, keyword: str, reference_keyword: str
) -> None:
    # Given: literal data in a schema for a custom evaluator
    literal = {
        reference_keyword: "https://example.com/schema",
        "properties": {"value": {reference_keyword: "file:///private/schema"}},
    }
    payload = [literal] if keyword in {"examples", "enum"} else literal
    schema = {"type": "object", "properties": {"value": {keyword: payload}}}
    name = f"literal-agent-{uuid4().hex[:12]}"

    # When: registering and using the custom evaluator via public APIs
    registration = client.post(
        "/api/v1/agents/initAgent",
        json={
            "agent": {"agent_name": name},
            "evaluators": [{"name": "custom", "config_schema": schema}],
        },
    )
    assert registration.status_code == 200, registration.text
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    data["condition"]["evaluator"] = {"name": f"{name}:custom", "config": {"value": literal}}
    control = client.put(
        "/api/v1/controls", json={"name": f"control-{uuid4().hex[:12]}", "data": data}
    )

    # Then: both registration and actual config validation accept the literal keys
    assert control.status_code == 200, control.text


def test_rust_local_pointer_into_literal_data_cannot_enable_retrieval(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Given: a local pointer targets data that can be interpreted as a schema.
    # Guard native compilation against a missing retriever before exercising it.
    retrieval = Mock(wraps=evaluator_utils._deny_schema_retrieval)

    def compile_offline(schema: dict[str, Any], *, retriever: Callable[[str], Any]) -> Validator:
        assert retriever is evaluator_utils._deny_schema_retrieval
        return validator_for(schema, retriever=retrieval)

    monkeypatch.setattr(evaluator_utils, "validator_for", compile_offline)
    schema = {"$ref": "#/default", "default": {"$ref": "https://example.com/schema"}}

    # When: the real Rust validator follows the local pointer
    with pytest.raises(ConfigSchemaValidationError, match="^Config schema validation failed$"):
        validate_config_against_schema({}, schema)

    # Then: the deny retriever blocks external retrieval without any guard bypass
    retrieval.assert_called()


@pytest.mark.parametrize("use_local_reference", [False, True])
def test_public_validation_preserves_ordinary_and_local_schemas(
    client: TestClient, use_local_reference: bool
) -> None:
    # Given: a custom evaluator with an inline or local-reference constraint
    constraint = {"type": "integer", "minimum": 0, "title": "PRIVATE_SCHEMA_TITLE"}
    schema = {
        "$id": "https://example.invalid/PRIVATE_SCHEMA_ID",
        "$defs": {"value": constraint},
        "properties": {"value": {"$ref": "#/$defs/value"} if use_local_reference else constraint},
    }
    name = f"compatible-agent-{uuid4().hex[:12]}"
    registration = client.post(
        "/api/v1/agents/initAgent",
        json={
            "agent": {"agent_name": name},
            "evaluators": [{"name": "custom", "config_schema": schema}],
        },
    )
    assert registration.status_code == 200, registration.text
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    data["condition"]["evaluator"] = {"name": f"{name}:custom", "config": {"value": 42}}

    # When: creating a valid control, followed by an incompatible config update
    valid = client.put(
        "/api/v1/controls", json={"name": f"control-{uuid4().hex[:12]}", "data": data}
    )
    assert valid.status_code == 200, valid.text
    data["condition"]["evaluator"]["config"] = {"value": "PRIVATE_INSTANCE_VALUE"}
    invalid = client.put(f"/api/v1/controls/{valid.json()['control_id']}/data", json={"data": data})

    # Then: ordinary/local schemas still enforce types without exposing input or schema data
    assert invalid.status_code == 422, invalid.text
    assert "PRIVATE_" not in invalid.text
    assert "https://example.invalid/" not in invalid.text


@pytest.mark.parametrize(
    "schema",
    [
        {"$ref": "http://127.0.0.1/PRIVATE_REFERENCED_URL"},
        {"$ref": "https://example.invalid/PRIVATE_REFERENCED_URL"},
        {"$ref": "file:///PRIVATE_REFERENCED_URL"},
        {"$ref": "PRIVATE_REFERENCED_URL.json"},
        {"type": "PRIVATE_INVALID_SCHEMA_TYPE"},
    ],
)
def test_builtin_json_public_config_errors_are_generic(
    client: TestClient, schema: dict[str, str]
) -> None:
    # Given: an unsafe or malformed builtin JSON schema with private input values
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    data["condition"]["evaluator"] = {
        "name": "json",
        "config": {
            "json_schema": {**schema, "default": {"value": "PRIVATE_INSTANCE_VALUE"}},
        },
    }

    # When: submitting the config through the public control endpoint
    response = client.put(
        "/api/v1/controls", json={"name": f"control-{uuid4().hex[:12]}", "data": data}
    )

    # Then: no schema contents, input values, or referenced URLs are returned
    assert response.status_code == 422, response.text
    assert "PRIVATE_" not in response.text
    assert "http://127.0.0.1/" not in response.text
    assert "https://example.invalid/" not in response.text
    assert "file:///" not in response.text


@pytest.mark.parametrize("registration_path", [True, False])
@pytest.mark.parametrize(
    "reference",
    ["https://example.com/schema.json", "file:///tmp/schema.json", "schemas/common.json"],
)
def test_documented_external_references_fail_publicly_without_retrieval(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    registration_path: bool,
    reference: str,
) -> None:
    # Given: the exact rejected schema, submitted as config_schema or json_schema
    schema = {"$ref": reference}
    name = f"reference-example-{uuid4().hex[:12]}"
    agent_payload = {
        "agent": {"agent_name": name},
        "evaluators": [{"name": "custom", "config_schema": schema}],
    }
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    data["condition"]["evaluator"] = {"name": "json", "config": {"json_schema": schema}}
    compile_schema = Mock(side_effect=AssertionError("Unsafe schema reached native compiler"))
    monkeypatch.setattr(evaluator_utils, "validator_for", compile_schema)
    io = Mock(side_effect=AssertionError("Unexpected external retrieval"))
    monkeypatch.setattr("urllib.request.urlopen", io)
    monkeypatch.setattr("builtins.open", io)

    # When: submitting one of the documented rejected examples through its public path
    if registration_path:
        response = client.post("/api/v1/agents/initAgent", json=agent_payload)
    else:
        response = client.put("/api/v1/controls", json={"name": name, "data": data})

    # Then: rejection is generic, with no reference, schema, or input echoed or retrieved
    assert response.status_code == 422, response.text
    assert [error["message"] for error in response.json()["errors"]] == [
        "Value error, Only in-document JSON Schema references are supported"
    ]
    assert reference not in response.text
    assert '"$ref"' not in response.text
    assert '"json_schema":' not in response.text
    io.assert_not_called()
    compile_schema.assert_not_called()


@pytest.mark.parametrize("registration_path", [True, False])
def test_documented_user_id_reference_succeeds_through_public_paths(
    client: TestClient, registration_path: bool
) -> None:
    # Given: the exact documented in-document reference example
    schema = {
        "$defs": {"user_id": {"type": "string"}},
        "type": "object",
        "properties": {"user_id": {"$ref": "#/$defs/user_id"}},
    }
    name = f"local-reference-{uuid4().hex[:12]}"
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    if registration_path:
        registration = client.post(
            "/api/v1/agents/initAgent",
            json={
                "agent": {"agent_name": name},
                "evaluators": [{"name": "custom", "config_schema": schema}],
            },
        )
        assert registration.status_code == 200, registration.text
        data["condition"]["evaluator"] = {
            "name": f"{name}:custom",
            "config": {"user_id": "user-42"},
        }
    else:
        data["condition"]["evaluator"] = {"name": "json", "config": {"json_schema": schema}}

    # When: creating a control using the registered schema or builtin JSON config
    response = client.put("/api/v1/controls", json={"name": name, "data": data})

    # Then: schema registration/config validation and control creation succeed
    assert response.status_code == 200, response.text
