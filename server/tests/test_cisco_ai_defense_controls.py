"""Control API coverage for the optional Cisco AI Defense evaluator."""

from copy import deepcopy
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from agent_control_server.models import Control

from .conftest import engine
from .utils import VALID_CONTROL_PAYLOAD


def _control_data(config: dict[str, str]) -> dict[str, Any]:
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    data["condition"]["evaluator"] = {"name": "cisco.ai_defense", "config": config}
    return data


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("api_key_env", "an-unrelated-setting"),
        ("api_url", "https://unapproved.example.invalid/api/v1/inspect/chat"),
    ],
)
def test_create_rejects_cisco_credential_and_destination_overrides(
    client: TestClient,
    field: str,
    value: str,
) -> None:
    # When: creating a control with a prohibited setting.
    resp = client.put(
        "/api/v1/controls",
        json={
            "name": "cisco-test",
            "data": _control_data({field: value}),
        },
    )

    # Then: creation fails with a field error and no control is stored.
    assert resp.status_code == 422
    assert any(error["field"].endswith(field) for error in resp.json()["errors"])
    assert value not in resp.text
    assert client.get("/api/v1/controls", params={"name": "cisco-test"}).json()["controls"] == []


def test_update_rejects_a_prohibited_cisco_setting_and_keeps_saved_data(client: TestClient) -> None:
    # Given: an existing control using an approved endpoint.
    original = {
        "api_url": "https://ap.api.inspect.aidefense.security.cisco.com/api/v1/inspect/chat"
    }
    created = client.put(
        "/api/v1/controls",
        json={
            "name": "cisco-test",
            "data": _control_data(original),
        },
    )
    assert created.status_code == 200, created.text
    control_id = created.json()["control_id"]
    path = f"/api/v1/controls/{control_id}/data"

    # When: an update tries to add the removed credential selector.
    resp = client.put(path, json={"data": _control_data({"api_key_env": "AI_DEFENSE_API_KEY"})})

    # Then: the server rejects the change and retains the original config.
    assert resp.status_code == 422
    assert client.get(path).json()["data"]["condition"]["evaluator"]["config"] == original


def test_create_rejects_a_rendered_template_with_an_unapproved_cisco_url(
    client: TestClient,
) -> None:
    # Given: a complete control template with a destination parameter.
    definition: dict[str, Any] = _control_data({})
    del definition["enabled"]
    definition["condition"]["evaluator"]["config"]["api_url"] = {"$param": "endpoint"}
    data = {
        "template": {
            "parameters": {"endpoint": {"type": "string", "label": "Endpoint"}},
            "definition_template": definition,
        },
        "template_values": {"endpoint": "https://unapproved.example.invalid/"},
    }

    # When: creating a control from the template.
    resp = client.put("/api/v1/controls", json={"name": "cisco-template", "data": data})

    # Then: the rendered config fails validation.
    assert resp.status_code == 422
    assert any(error["field"].endswith("api_url") for error in resp.json()["errors"]), resp.text


def test_clone_rejects_a_stored_legacy_cisco_config(client: TestClient) -> None:
    # Given: a control saved before the credential selector was removed.
    with Session(engine) as session:
        control = Control(
            name="legacy-cisco", data=_control_data({"api_key_env": "AI_DEFENSE_API_KEY"})
        )
        session.add(control)
        session.commit()
        control_id = control.id

    # When: cloning the old control and binding it to a target.
    resp = client.post(
        f"/api/v1/controls/{control_id}/clone-and-bind",
        json={
            "name": "cloned-cisco",
            "target_binding": {"target_id": "test-stream", "target_type": "log_stream"},
        },
    )

    # Then: the legacy config cannot be stored in a new control.
    assert resp.status_code == 422
    assert resp.json()["error_code"] == "CORRUPTED_DATA"
    assert client.get("/api/v1/controls", params={"name": "cloned-cisco"}).json()["controls"] == []
