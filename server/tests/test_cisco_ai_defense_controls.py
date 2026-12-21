"""Control API coverage for the optional Cisco AI Defense evaluator."""

from copy import deepcopy
from typing import Any

import pytest
from agent_control_engine import core as engine_core
from agent_control_evaluators import clear_evaluator_cache
from agent_control_models import EvaluatorSpec
from agent_control_server.models import Control, ControlBinding
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from .conftest import engine
from .utils import VALID_CONTROL_PAYLOAD


def _control_data(config: dict[str, str]) -> dict[str, Any]:
    data = deepcopy(VALID_CONTROL_PAYLOAD)
    data["condition"]["evaluator"] = {"name": "cisco.ai_defense", "config": config}
    return data


def _seed_legacy_control(config: dict[str, str]) -> int:
    with Session(engine) as session:
        control = Control(name="legacy-cisco", data=_control_data(config))
        session.add(control)
        session.commit()
        return control.id


def _create_agent_with_cisco_and_regex(client: TestClient) -> int:
    resp = client.post(
        "/api/v1/agents/initAgent",
        json={"agent": {"agent_name": "cisco-test-agent"}, "steps": []},
    )
    assert resp.status_code == 200, resp.text
    regex = deepcopy(VALID_CONTROL_PAYLOAD)
    regex["action"] = {"decision": "observe"}
    for name, data in [("regex-control", regex), ("cisco-control", _control_data({}))]:
        resp = client.put("/api/v1/controls", json={"name": name, "data": data})
        assert resp.status_code == 200, resp.text
        control_id: int = resp.json()["control_id"]
        assigned = client.post(f"/api/v1/agents/cisco-test-agent/controls/{control_id}")
        assert assigned.status_code == 200, assigned.text
    return control_id


def _replace_with_legacy_data(control_id: int, data: dict[str, Any]) -> None:
    with Session(engine) as session:
        session.get_one(Control, control_id).data = data
        session.commit()


def _evaluate(client: TestClient, text: str) -> dict[str, Any]:
    resp = client.post(
        "/api/v1/evaluation",
        json={
            "agent_name": "cisco-test-agent",
            "stage": "pre",
            "step": {"type": "llm", "name": "test-step", "input": text},
        },
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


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
    control_id = _seed_legacy_control({"api_key_env": "AI_DEFENSE_API_KEY"})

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


@pytest.mark.parametrize("suffix", ["", "/by-key"])
def test_direct_binding_rejects_a_stored_legacy_cisco_config(
    client: TestClient, suffix: str
) -> None:
    # Given: a stored control that needs to be migrated before it can be newly attached.
    control_id = _seed_legacy_control({"api_key_env": "AI_DEFENSE_API_KEY"})

    # When: attaching it directly, including through the idempotent API.
    resp = client.put(
        f"/api/v1/control-bindings{suffix}",
        json={"control_id": control_id, "target_type": "log_stream", "target_id": "test-stream"},
    )

    # Then: validation fails before a binding is stored.
    assert resp.status_code == 422, resp.text
    assert resp.json()["error_code"] == "CORRUPTED_DATA"
    with Session(engine) as session:
        assert (
            session.scalar(select(ControlBinding.id).where(ControlBinding.control_id == control_id))
            is None
        )


def test_direct_binding_allows_an_unrendered_template(client: TestClient) -> None:
    # Given: a draft template whose required endpoint parameter is not supplied yet.
    definition: dict[str, Any] = _control_data({})
    del definition["enabled"]
    definition["condition"]["evaluator"]["config"]["api_url"] = {"$param": "endpoint"}
    created = client.put(
        "/api/v1/controls",
        json={
            "name": "draft-cisco-template",
            "data": {
                "template": {
                    "parameters": {"endpoint": {"type": "string", "label": "Endpoint"}},
                    "definition_template": definition,
                },
                "template_values": {},
            },
        },
    )
    assert created.status_code == 200, created.text
    control_id = created.json()["control_id"]

    # When: the draft control is attached to a target before rendering.
    resp = client.put(
        "/api/v1/control-bindings",
        json={"control_id": control_id, "target_type": "log_stream", "target_id": "draft"},
    )

    # Then: draft templates remain attachable while their required values are pending.
    assert resp.status_code == 200, resp.text


@pytest.mark.parametrize("state", ["disabled", "outside-scope", "applicable"])
def test_stale_cisco_control_does_not_stop_unrelated_evaluation(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    state: str,
) -> None:
    # Given: a previously attached Cisco control with an unsupported stored config.
    control_id = _create_agent_with_cisco_and_regex(client)
    stale = _control_data({"api_url": "https://unapproved.example.invalid/"})
    if state == "disabled":
        stale["enabled"] = False
    elif state == "outside-scope":
        stale["scope"]["stages"] = ["post"]
    _replace_with_legacy_data(control_id, stale)

    get_evaluator = engine_core.get_evaluator_instance
    requested_evaluators: list[str] = []

    def capture_requested_evaluator(spec: EvaluatorSpec) -> Any:
        requested_evaluators.append(spec.name)
        if spec.name != "regex":
            raise RuntimeError("An invalid Cisco config reached the evaluator factory")
        return get_evaluator(spec)

    monkeypatch.setattr(engine_core, "get_evaluator_instance", capture_requested_evaluator)

    # When: evaluating a request matching the unrelated regex control.
    result = _evaluate(client, "x benign input")

    # Then: the regex ran and only an applicable Cisco deny control fails closed.
    assert requested_evaluators == ["regex"]
    assert [match["control_name"] for match in result["matches"]] == ["regex-control"]
    if state == "applicable":
        assert result["is_safe"] is False
        assert [error["control_id"] for error in result["errors"]] == [control_id]
    else:
        assert result["is_safe"] is True
        assert not result["errors"]


@pytest.mark.parametrize("migrate", [False, True])
def test_cisco_and_regex_run_together_when_using_the_fixed_setting(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    migrate: bool,
) -> None:
    # Given: the optional evaluator and a legacy control with the former default field.
    cisco_client = pytest.importorskip("agent_control_evaluator_cisco.ai_defense.client")
    monkeypatch.setenv("AI_DEFENSE_API_KEY", "test-key")
    clear_evaluator_cache()

    async def inspect(
        evaluator_client: Any, *, messages: list[dict[str, str]], **_: object
    ) -> dict[str, bool]:
        assert evaluator_client.api_key == "test-key"
        return {"is_safe": messages[0]["content"] != "x test deny marker"}

    monkeypatch.setattr(cisco_client.AIDefenseClient, "chat_inspect", inspect)
    control_id = _create_agent_with_cisco_and_regex(client)
    _replace_with_legacy_data(control_id, _control_data({"api_key_env": "AI_DEFENSE_API_KEY"}))
    if migrate:
        resp = client.put(
            f"/api/v1/controls/{control_id}/data",
            json={"data": _control_data({})},
        )
        assert resp.status_code == 200, resp.text

    # When: evaluating a benign request and a request that the test evaluator denies.
    try:
        benign = _evaluate(client, "x benign input")
        denied = _evaluate(client, "x test deny marker")
    finally:
        clear_evaluator_cache()

    # Then: both controls run when the response is benign, and Cisco can still deny.
    assert benign["is_safe"] is True and not benign["errors"]
    assert [match["control_name"] for match in benign["matches"]] == ["regex-control"]
    assert [match["control_id"] for match in benign["non_matches"]] == [control_id]
    assert denied["is_safe"] is False and not denied["errors"]
    assert control_id in {match["control_id"] for match in denied["matches"]}
