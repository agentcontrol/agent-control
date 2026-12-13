"""End-to-end coverage for evaluation requests with target context.

The evaluation endpoint resolves the same merged effective set as
``initAgent`` and ``GET /agents/{name}/controls``: the de-duplicated
union of the agent's direct controls, policy-derived controls, and (when
``target_type`` and ``target_id`` are both supplied) controls bound to
that target via enabled bindings in the same namespace.
"""

from __future__ import annotations

import uuid
from copy import deepcopy
from typing import Any

import pytest
from fastapi.testclient import TestClient

from .utils import VALID_CONTROL_PAYLOAD, canonicalize_control_payload


def _agent_payload(agent_name: str) -> dict[str, Any]:
    return {
        "agent": {
            "agent_name": agent_name,
            "agent_description": "test agent",
            "agent_version": "1.0",
        },
        "steps": [],
    }


def _register_agent(client: TestClient, agent_name: str) -> None:
    resp = client.post("/api/v1/agents/initAgent", json=_agent_payload(agent_name))
    assert resp.status_code == 200, resp.text


def _create_control(client: TestClient, step_names: list[str] | None = None) -> int:
    payload = canonicalize_control_payload(deepcopy(VALID_CONTROL_PAYLOAD))
    if step_names is not None:
        payload["scope"]["step_names"] = step_names
    resp = client.put(
        "/api/v1/controls",
        json={"name": f"control-{uuid.uuid4().hex[:12]}", "data": payload},
    )
    assert resp.status_code == 200, resp.text
    return int(resp.json()["control_id"])


def _create_binding(
    client: TestClient,
    *,
    control_id: int,
    target_type: str = "env",
    target_id: str = "prod",
    enabled: bool = True,
) -> int:
    body: dict[str, Any] = {
        "target_type": target_type,
        "target_id": target_id,
        "control_id": control_id,
        "enabled": enabled,
    }
    resp = client.put("/api/v1/control-bindings", json=body)
    assert resp.status_code == 200, resp.text
    return int(resp.json()["binding_id"])


def _evaluate(
    client: TestClient,
    *,
    agent_name: str,
    target_type: str | None = None,
    target_id: str | None = None,
    input_text: str = "x marks the spot",
    step_name: str = "test-step",
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "agent_name": agent_name,
        "step": {
            "type": "llm",
            "name": step_name,
            "input": input_text,
            "context": {},
        },
        "stage": "pre",
    }
    if target_type is not None:
        body["target_type"] = target_type
    if target_id is not None:
        body["target_id"] = target_id
    resp = client.post("/api/v1/evaluation", json=body)
    return {"status": resp.status_code, "body": resp.json()}


def test_target_binding_runs_through_evaluation(client: TestClient) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)
    control_id = _create_control(client)
    _create_binding(client, control_id=control_id)

    result = _evaluate(client, agent_name=agent_name, target_type="env", target_id="prod")
    assert result["status"] == 200
    body = result["body"]
    # The control denies on regex 'x' which appears in the default input.
    assert body["is_safe"] is False
    assert body["matches"] and body["matches"][0]["control_id"] == control_id


def test_unmatched_target_returns_safe(client: TestClient) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    # No binding exists for this target.
    result = _evaluate(client, agent_name=agent_name, target_type="env", target_id="dev")
    assert result["status"] == 200
    assert result["body"]["is_safe"] is True


def test_disabled_binding_excludes_control_at_runtime(client: TestClient) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)
    control_id = _create_control(client)
    _create_binding(client, control_id=control_id, enabled=False)

    result = _evaluate(client, agent_name=agent_name, target_type="env", target_id="prod")
    assert result["status"] == 200
    assert result["body"]["is_safe"] is True


def test_partial_target_pair_rejected(client: TestClient) -> None:
    body = {
        "agent_name": "mytestagent01",
        "step": {"type": "llm", "name": "s", "input": "hi"},
        "stage": "pre",
        "target_type": "env",
    }
    resp = client.post("/api/v1/evaluation", json=body)
    assert resp.status_code == 422


def test_evaluation_without_registered_agent_returns_404(client: TestClient) -> None:
    result = _evaluate(
        client,
        agent_name="never-registered-agent",
        target_type="env",
        target_id="prod",
    )
    assert result["status"] == 404


def test_target_evaluation_includes_direct_attachments(client: TestClient) -> None:
    """Even on the target-bearing path, agent's direct controls still apply."""
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    direct_control_id = _create_control(client)
    target_control_id = _create_control(client)

    attach = client.post(
        f"/api/v1/agents/{agent_name}/controls/{direct_control_id}",
    )
    assert attach.status_code == 200, attach.text

    _create_binding(client, control_id=target_control_id)

    result = _evaluate(
        client, agent_name=agent_name, target_type="env", target_id="prod"
    )
    assert result["status"] == 200
    body = result["body"]
    matched_ids = {m["control_id"] for m in (body.get("matches") or [])}
    # Both direct and target controls fire on the same input.
    assert direct_control_id in matched_ids
    assert target_control_id in matched_ids


def test_stream_filter_rollout_and_runtime_resolution(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    flag = "GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES"
    monkeypatch.delenv(flag, raising=False)
    # Given: one shared control and an agent with a direct attachment to it.
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)
    control_id = _create_control(client, step_names=["book"])
    response = client.post(f"/api/v1/agents/{agent_name}/controls/{control_id}")
    assert response.status_code == 200, response.text
    target = {"target_type": "env", "target_id": "prod", "control_id": control_id}
    _create_binding(client, control_id=control_id, target_id="legacy")
    invalid = client.put("/api/v1/control-bindings", json={**target, "step_names": ["book"]})
    assert invalid.status_code == 400, invalid.text

    monkeypatch.setenv(flag, "enabled")

    # When: each stream attaches the same control with its own filter.
    for target_id, step_filter in (
        ("prod", {"step_names": ["book"]}),
        ("dev", {"step_name_regex": "^reserve"}),
        ("blank", {"step_names": []}),
    ):
        response = client.put(
            "/api/v1/control-bindings/by-key",
            json={**target, "target_id": target_id, **step_filter},
        )
        assert response.status_code == 200, response.text

    # Then: evaluation and the SDK's refresh payload use the stream-specific scope.
    for target_id, step_name, is_safe in (
        ("prod", "book", False),
        ("prod", "reserve_ticket", True),
        ("dev", "reserve_ticket", False),
        ("dev", "book", True),
        ("blank", "anything", False),
        ("legacy", "book", False),
        ("legacy", "reserve_ticket", True),
        ("missing", "book", True),
    ):
        result = _evaluate(
            client,
            agent_name=agent_name,
            target_type="env",
            target_id=target_id,
            step_name=step_name,
        )
        assert result["status"] == 200, result
        assert result["body"]["is_safe"] is is_safe

    params = {"target_type": "env", "target_id": "prod"}
    for method, url, kwargs in (
        ("GET", f"/api/v1/agents/{agent_name}/controls", {"params": params}),
        (
            "POST",
            "/api/v1/agents/initAgent",
            {"json": {**_agent_payload(agent_name), **params}},
        ),
    ):
        response = client.request(method, url, **kwargs)
        assert response.status_code == 200, response.text
        assert response.json()["controls"][0]["control"]["scope"]["step_names"] == ["book"]

    response = client.post("/api/v1/control-bindings/by-key:delete", json=target)
    assert response.status_code == 200, response.text
    assert _evaluate(client, agent_name=agent_name, **params, step_name="book")["body"]["is_safe"]
    assert not _evaluate(client, agent_name=agent_name, step_name="book")["body"]["is_safe"]

    # With the flag off, the legacy union and the definition's filter apply.
    monkeypatch.setenv(flag, "disabled")
    assert not _evaluate(client, agent_name=agent_name, **params, step_name="book")["body"][
        "is_safe"
    ]
    dev_params = {**params, "target_id": "dev"}
    for target_id, step_name, is_safe in (
        ("dev", "book", False),
        ("dev", "reserve_ticket", True),
        ("blank", "anything", True),
    ):
        result = _evaluate(
            client,
            agent_name=agent_name,
            target_type="env",
            target_id=target_id,
            step_name=step_name,
        )
        assert result["status"] == 200, result
        assert result["body"]["is_safe"] is is_safe
    response = client.get("/api/v1/control-bindings", params=dev_params)
    assert response.status_code == 200, response.text
    assert response.json()["bindings"][0]["step_name_regex"] == "^reserve"

    refresh_url = f"/api/v1/agents/{agent_name}/controls"
    response = client.get(refresh_url, params=dev_params)
    assert response.status_code == 200, response.text
    scope = response.json()["controls"][0]["control"]["scope"]
    assert scope["step_names"] == ["book"]
    assert scope.get("step_name_regex") is None

    monkeypatch.setenv(flag, "enabled")
    result = _evaluate(client, agent_name=agent_name, **dev_params, step_name="reserve_ticket")
    assert result["status"] == 200, result
    assert result["body"]["is_safe"] is False
    response = client.get(refresh_url, params=dev_params)
    assert response.status_code == 200, response.text
    scope = response.json()["controls"][0]["control"]["scope"]
    assert scope["step_name_regex"] == "^reserve"


@pytest.mark.parametrize("has_disabled_binding", [False, True])
def test_confirm_attach_edit_filter_and_detach(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, has_disabled_binding: bool
) -> None:
    flag = "GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES"
    monkeypatch.delenv(flag, raising=False)
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)
    control_id = _create_control(client, step_names=["legacy"])
    params = {"target_type": "env", "target_id": "booking"}
    key = {**params, "control_id": control_id}
    binding_url = "/api/v1/control-bindings"
    previous_id = None
    if has_disabled_binding:
        previous_id = _create_binding(
            client, control_id=control_id, target_id="booking", enabled=False
        )
    _create_binding(client, control_id=control_id, target_id="other")
    monkeypatch.setenv(flag, "enabled")

    # A rejected confirmation leaves the stream unattached or disabled.
    response = client.put(
        f"{binding_url}/by-key",
        json={**key, "step_names": ["book"], "step_name_regex": "^book"},
    )
    assert response.status_code == 422, response.text
    response = client.get(binding_url, params=params)
    assert response.status_code == 200, response.text
    bindings = response.json()["bindings"]
    if has_disabled_binding:
        assert len(bindings) == 1
        assert bindings[0]["enabled"] is False
    else:
        assert bindings == []

    response = client.put(f"{binding_url}/by-key", json={**key, "step_names": ["book"]})
    assert response.status_code == 200, response.text
    assert response.json()["created"] is (not has_disabled_binding)
    assert response.json()["enabled"] is True
    if previous_id is not None:
        assert response.json()["binding_id"] == previous_id
    assert not _evaluate(client, agent_name=agent_name, **params, step_name="book")["body"][
        "is_safe"
    ]

    response = client.patch(f"{binding_url}/by-key", json={**key, "step_name_regex": "^reserve"})
    assert response.status_code == 200, response.text
    assert response.json()["enabled"] is True
    response = client.get(binding_url, params=params)
    assert response.status_code == 200, response.text
    binding = response.json()["bindings"][0]
    assert binding.get("step_names") is None
    assert binding["step_name_regex"] == "^reserve"
    assert _evaluate(client, agent_name=agent_name, **params, step_name="book")["body"]["is_safe"]
    assert not _evaluate(client, agent_name=agent_name, **params, step_name="reserve_table")[
        "body"
    ]["is_safe"]

    response = client.post(f"{binding_url}/by-key:delete", json=key)
    assert response.status_code == 200, response.text
    assert response.json()["deleted"] is True
    response = client.get(binding_url, params=params)
    assert response.status_code == 200, response.text
    assert response.json()["bindings"] == []
    assert _evaluate(client, agent_name=agent_name, **params, step_name="reserve_table")["body"][
        "is_safe"
    ]
    assert not _evaluate(
        client, agent_name=agent_name, target_type="env", target_id="other", step_name="legacy"
    )["body"]["is_safe"]
