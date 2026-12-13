import uuid
from copy import deepcopy
from typing import Any

import pytest
from agent_control_server.models import Control
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from .conftest import engine


def create_control(client: TestClient, data: dict[str, Any] | None = None) -> int:
    name = f"control-{uuid.uuid4()}"
    payload = data if data is not None else VALID_CONTROL_DATA
    resp = client.put("/api/v1/controls", json={"name": name, "data": payload})
    assert resp.status_code == 200
    cid = resp.json()["control_id"]
    assert isinstance(cid, int)
    return cid


def create_unconfigured_control(name: str | None = None) -> int:
    control = Control(name=name or f"control-{uuid.uuid4()}", data={})
    with Session(engine) as session:
        session.add(control)
        session.commit()
        session.refresh(control)
        return int(control.id)


def test_create_control_returns_id(client: TestClient) -> None:
    # Given: no prior controls
    # When: creating a control via API
    resp = client.put(
        "/api/v1/controls",
        json={"name": f"control-{uuid.uuid4()}", "data": VALID_CONTROL_DATA},
    )
    # Then: a control_id is returned (integer)
    assert resp.status_code == 200
    assert isinstance(resp.json()["control_id"], int)


def test_create_control_with_data_stores_configured_payload(client: TestClient) -> None:
    # Given: a valid control payload included during create
    name = f"control-{uuid.uuid4()}"

    # When: creating the control with data in one request
    resp = client.put("/api/v1/controls", json={"name": name, "data": VALID_CONTROL_DATA})

    # Then: the control is created successfully
    assert resp.status_code == 200, resp.text
    control_id = resp.json()["control_id"]

    # When: reading back its data
    data_resp = client.get(f"/api/v1/controls/{control_id}/data")

    # Then: the configured payload was stored immediately
    assert data_resp.status_code == 200
    data = data_resp.json()["data"]
    assert data["description"] == VALID_CONTROL_DATA["description"]
    assert data["execution"] == VALID_CONTROL_DATA["execution"]
    assert data["condition"]["evaluator"] == VALID_CONTROL_DATA["condition"]["evaluator"]


def test_create_control_invalid_data_returns_422_without_persisting(client: TestClient) -> None:
    # Given: a create request whose control data fails evaluator validation
    name = f"control-{uuid.uuid4()}"
    invalid_data = deepcopy(VALID_CONTROL_DATA)
    invalid_data["condition"]["evaluator"] = {
        "name": "list",
        "config": {
            "values": ["a", "b"],
            "logic": "invalid_logic",
            "match_on": "match",
        },
    }

    # When: creating the control with invalid data
    resp = client.put("/api/v1/controls", json={"name": name, "data": invalid_data})

    # Then: the request is rejected
    assert resp.status_code == 422

    # And: no shell control was persisted
    list_resp = client.get("/api/v1/controls", params={"name": name})
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["pagination"]["total"] == 0
    assert body["controls"] == []


def test_create_control_without_data_returns_422(client: TestClient) -> None:
    resp = client.put("/api/v1/controls", json={"name": f"control-{uuid.uuid4()}"})
    assert resp.status_code == 422


def test_get_control_data_initially_unconfigured(client: TestClient) -> None:
    # Given: an invalid legacy control row with an empty payload
    control_id = create_unconfigured_control()
    # When: fetching its data
    resp = client.get(f"/api/v1/controls/{control_id}/data")
    # Then: 422 because empty data is invalid stored control data
    assert resp.status_code == 422
    response_data = resp.json()
    assert response_data["error_code"] == "CORRUPTED_DATA"
    assert "invalid data" in response_data.get("detail", "").lower()


def test_get_control_schema_returns_control_definition_schema(client: TestClient) -> None:
    resp = client.get("/api/v1/controls/schema")

    assert resp.status_code == 200, resp.text
    schema = resp.json()["schema"]
    properties = schema["properties"]

    assert schema["type"] == "object"
    assert {"execution", "condition", "action"}.issubset(properties)
    assert set(schema["required"]) >= {"execution", "condition", "action"}
    assert "condition" in properties
    assert "$defs" in schema


VALID_CONTROL_DATA = {
    "description": "Test Control",
    "enabled": True,
    "execution": "server",
    "scope": {"step_types": ["llm"], "stages": ["pre"]},
    "condition": {
        "selector": {"path": "input"},
        "evaluator": {
            "name": "regex",
            "config": {"pattern": "test", "flags": []}
        },
    },
    "action": {"decision": "deny"},
    "tags": ["test"]
}

def test_set_control_data_replaces_existing(client: TestClient) -> None:
    # Given: a legacy control with empty data
    control_id = create_unconfigured_control()
    # When: setting data
    payload = VALID_CONTROL_DATA
    resp_put = client.put(f"/api/v1/controls/{control_id}/data", json={"data": payload})
    # Then: update succeeds
    assert resp_put.status_code == 200, resp_put.text
    assert resp_put.json()["success"] is True

    # When: reading back
    resp_get = client.get(f"/api/v1/controls/{control_id}/data")
    # Then: data matches payload (with defaults filled in)
    assert resp_get.status_code == 200
    data = resp_get.json()["data"]
    # Core fields should match
    assert data["description"] == payload["description"]
    assert data["enabled"] == payload["enabled"]
    assert data["execution"] == payload["execution"]
    assert data["scope"] == payload["scope"]
    assert data["condition"]["evaluator"] == payload["condition"]["evaluator"]
    assert data["action"] == payload["action"]
    assert data["condition"]["selector"]["path"] == payload["condition"]["selector"]["path"]


def test_set_control_data_accepts_legacy_leaf_payload(client: TestClient) -> None:
    # Given: a legacy flat selector/evaluator payload
    control_id = create_control(client)
    payload = deepcopy(VALID_CONTROL_DATA)
    payload["selector"] = payload["condition"]["selector"]
    payload["evaluator"] = payload["condition"]["evaluator"]
    payload.pop("condition")

    # When: saving and reading back the control data
    resp_put = client.put(f"/api/v1/controls/{control_id}/data", json={"data": payload})

    # Then: the stored response is canonicalized into condition form
    assert resp_put.status_code == 200, resp_put.text
    resp_get = client.get(f"/api/v1/controls/{control_id}/data")
    assert resp_get.status_code == 200
    data = resp_get.json()["data"]
    assert "selector" not in data
    assert "evaluator" not in data
    assert data["condition"]["selector"]["path"] == "input"
    assert data["condition"]["evaluator"]["name"] == "regex"


def test_set_control_data_with_empty_dict_fails(client: TestClient) -> None:
    # Given: a control with non-empty data
    control_id = create_control(client)
    # When: setting empty dict
    resp_put = client.put(f"/api/v1/controls/{control_id}/data", json={"data": {}})
    # Then: Fails 422 because strict schema is enforced
    assert resp_put.status_code == 422


def test_set_control_data_validates_nested_schema(client: TestClient) -> None:
    # Given: a control
    control_id = create_control(client)

    # When: setting invalid data (missing required fields)
    invalid_data = {"conditions": "test"}
    r = client.put(f"/api/v1/controls/{control_id}/data", json={"data": invalid_data})

    # Then: 422 Validation Error
    assert r.status_code == 422

    # Given: a non-existent control id
    missing = "99999999"
    # When: fetching data
    r = client.get(f"/api/v1/controls/{missing}/data")
    # Then: 404
    assert r.status_code == 404


def test_set_control_data_round_trip_preserves_scope_step_names(client: TestClient) -> None:
    # Given: a control and a payload with step_names set (and other optional scope fields null)
    control_id = create_control(client)
    payload: dict[str, Any] = dict(VALID_CONTROL_DATA)
    payload["scope"] = {
        "step_names": ["step-a", "step-b"],
        "step_types": None,
        "stages": None,
        "step_name_regex": None,
    }

    # When: saving then reloading the control data
    put_resp = client.put(f"/api/v1/controls/{control_id}/data", json={"data": payload})
    assert put_resp.status_code == 200, put_resp.text

    get_resp = client.get(f"/api/v1/controls/{control_id}/data")
    assert get_resp.status_code == 200, get_resp.text

    # Then: step_names are preserved across the round-trip
    data = get_resp.json()["data"]
    assert data["scope"]["step_names"] == ["step-a", "step-b"]


@pytest.mark.parametrize(
    ("existing_filter", "new_filter"),
    [
        ({}, {"step_names": ["book"]}),
        ({"step_names": ["book"]}, {}),
        ({"step_names": ["book"]}, {"step_names": ["cancel"]}),
        ({"step_name_regex": "^book"}, {"step_name_regex": "^cancel"}),
        ({"step_names": ["book"]}, {"step_name_regex": "^book"}),
    ],
)
def test_set_control_data_preserves_definition_filter_during_binding_rollout(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    existing_filter: dict[str, object],
    new_filter: dict[str, object],
) -> None:
    flag = "GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES"
    monkeypatch.setenv(flag, "enabled")
    payload = deepcopy(VALID_CONTROL_DATA)
    original_scope = {**payload["scope"], **existing_filter}
    control_id = create_control(client, {**payload, "scope": original_scope})
    url = f"/api/v1/controls/{control_id}/data"
    updated_payload = {
        **payload,
        "description": "Edited",
        "scope": {**payload["scope"], **new_filter},
    }

    response = client.put(url, json={"data": updated_payload})
    assert response.status_code == 400, response.text
    assert "is read-only" in response.json()["detail"]
    response = client.get(url)
    assert response.status_code == 200, response.text
    assert response.json()["data"]["description"] == payload["description"]
    assert response.json()["data"]["scope"] == original_scope

    response = client.put(url, json={"data": {**updated_payload, "scope": original_scope}})
    assert response.status_code == 200, response.text
    response = client.get(url)
    assert response.status_code == 200, response.text
    assert response.json()["data"]["description"] == "Edited"
    assert response.json()["data"]["scope"] == original_scope

    monkeypatch.setenv(flag, "disabled")
    response = client.put(url, json={"data": updated_payload})
    assert response.status_code == 200, response.text


@pytest.mark.parametrize(
    "definition_filter",
    [{"step_names": ["legacy"]}, {"step_name_regex": "^legacy"}, {}],
)
def test_list_controls_returns_definition_filter_separate_from_binding_filter(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, definition_filter: dict[str, object]
) -> None:
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    data = deepcopy(VALID_CONTROL_DATA)
    data["scope"] = {**data["scope"], **definition_filter}
    name = f"filter-summary-{uuid.uuid4()}"
    response = client.put("/api/v1/controls", json={"name": name, "data": data})
    assert response.status_code == 200, response.text
    control_id = response.json()["control_id"]
    response = client.put(
        "/api/v1/control-bindings/by-key",
        json={
            "control_id": control_id,
            "target_type": "log_stream",
            "target_id": "ls-prod",
            "step_names": [],
        },
    )
    assert response.status_code == 200, response.text

    response = client.get(
        "/api/v1/controls",
        params={
            "name": name,
            "include_attachments": True,
            "attachment_target_type": "log_stream",
            "attachment_target_id": "ls-prod",
        },
    )
    assert response.status_code == 200, response.text
    summary = response.json()["controls"][0]
    assert summary["id"] == control_id
    assert {k: summary[k] for k in ("step_names", "step_name_regex") if k in summary} == (
        definition_filter
    )
    assert summary["attachments"]["targets"][0]["step_names"] == []


def test_set_control_data_not_found(client: TestClient) -> None:
    # Given: a non-existent control id
    missing = "99999999"
    # When: setting data
    r = client.put(f"/api/v1/controls/{missing}/data", json={"data": VALID_CONTROL_DATA})
    # Then: 404
    assert r.status_code == 404


def test_set_control_data_requires_body_with_data_key(client: TestClient) -> None:
    # Given: a control id
    control_id = create_control(client)

    # When: body is missing
    r1 = client.put(f"/api/v1/controls/{control_id}/data", json=None)
    # Then: 422 validation error
    assert r1.status_code == 422

    # When: body without 'data'
    r2 = client.put(f"/api/v1/controls/{control_id}/data", json={})
    # Then: 422 validation error
    assert r2.status_code == 422


def test_create_control_duplicate_name_409(client: TestClient) -> None:
    # Given: a specific control name
    name = f"dup-control-{uuid.uuid4()}"
    r1 = client.put("/api/v1/controls", json={"name": name, "data": VALID_CONTROL_DATA})
    assert r1.status_code == 200
    # When: creating again with the same name
    r2 = client.put("/api/v1/controls", json={"name": name, "data": VALID_CONTROL_DATA})
    # Then: conflict
    assert r2.status_code == 409


# =============================================================================
# GET /controls/{id} Tests
# =============================================================================


def test_get_control_returns_metadata(client: TestClient) -> None:
    """Test GET /controls/{id} rejects active controls with invalid stored data."""
    # Given: a legacy control with a specific name and an invalid empty payload
    name = f"test-control-{uuid.uuid4()}"
    control_id = create_unconfigured_control(name)

    # When: fetching the control
    get_resp = client.get(f"/api/v1/controls/{control_id}")

    # Then: the API reports corrupted stored data instead of returning null data
    assert get_resp.status_code == 422
    body = get_resp.json()
    assert body["error_code"] == "CORRUPTED_DATA"
    assert "invalid data" in body["detail"].lower()


def test_get_control_with_data(client: TestClient) -> None:
    """Test GET /controls/{id} returns data when configured."""
    # Given: a control with data set
    control_id = create_control(client)
    client.put(f"/api/v1/controls/{control_id}/data", json={"data": VALID_CONTROL_DATA})

    # When: fetching the control
    get_resp = client.get(f"/api/v1/controls/{control_id}")

    # Then: returns the configured data
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert body["id"] == control_id
    assert body["data"] is not None
    assert body["data"]["description"] == VALID_CONTROL_DATA["description"]
    assert body["data"]["execution"] == VALID_CONTROL_DATA["execution"]


def test_get_control_not_found(client: TestClient) -> None:
    """Test GET /controls/{id} returns 404 for non-existent control."""
    # Given: a non-existent control id
    missing_id = 99999999

    # When: fetching the control
    resp = client.get(f"/api/v1/controls/{missing_id}")

    # Then: 404 (RFC 7807 format)
    assert resp.status_code == 404
    response_data = resp.json()
    assert "not found" in response_data.get("detail", "").lower()
