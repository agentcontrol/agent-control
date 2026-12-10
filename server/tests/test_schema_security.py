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
        "evaluators": [{"name": "custom", "config_schema": {keyword: reference}}],
    }

    # When: registering an evaluator
    response = client.post("/api/v1/agents/initAgent", json=payload)

    # Then: it is rejected at ingestion
    assert response.status_code == 422
    assert "Only in-document JSON Schema references" in response.text


@pytest.mark.parametrize(
    "reference",
    ["http://127.0.0.1/private", "https://example.invalid/private", "file:///private/schema"],
)
def test_validation_rejects_external_schema_without_compiling(
    monkeypatch: pytest.MonkeyPatch, reference: str
) -> None:
    # Given: call the validation boundary directly to model a stored/unvalidated schema
    compile_schema = Mock(side_effect=AssertionError("Unsafe schema reached compiler"))
    monkeypatch.setattr(evaluator_utils, "validator_for", compile_schema)

    # When: validating a schema that bypassed ingestion
    with pytest.raises(ConfigSchemaValidationError, match="^Config schema validation failed$"):
        validate_config_against_schema({}, {"allOf": [{"$ref": reference}]})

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
    schema = {"type": "object", "properties": {"value": {"enum": ["PRIVATE_SCHEMA_VALUE"]}}}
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
