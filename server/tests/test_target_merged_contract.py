"""End-to-end coverage for the merged effective-controls contract.

``initAgent``, ``GET /agents/{name}/controls`` and ``POST /evaluation``
all return the same de-duplicated union of:

- the agent's direct controls,
- policy-derived controls,
- and (when target context is supplied) controls bound to that target via
  enabled bindings in the same namespace.

These tests pin that all three surfaces agree on the same set for the
same inputs.
"""

from __future__ import annotations

import uuid
from copy import deepcopy
from typing import Any

import pytest
from agent_control_models.errors import ErrorCode
from fastapi import Request
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine

from agent_control_server.auth_framework import Operation, Principal, set_authorizer
from agent_control_server.errors import ForbiddenError
from agent_control_server.models import Control, controls_projects

from .utils import VALID_CONTROL_PAYLOAD, canonicalize_control_payload


class RecordingAuthorizer:
    """Authorizer that records operation/context pairs for endpoint contract tests."""

    def __init__(
        self,
        *,
        target_namespace_key: str = "default",
        project_id: uuid.UUID | None = None,
        rollout_enabled: bool = False,
    ) -> None:
        self.calls: list[tuple[Operation, dict[str, Any] | None]] = []
        self.target_namespace_key = target_namespace_key
        self.project_id = project_id
        self.rollout_enabled = rollout_enabled

    async def authorize(
        self,
        request: Request,
        operation: Operation,
        context: dict[str, Any] | None = None,
    ) -> Principal:
        del request
        self.calls.append((operation, context))
        namespace_key = (
            self.target_namespace_key
            if operation is Operation.CONTROL_BINDINGS_READ and context is not None
            else "default"
        )
        return Principal(
            namespace_key=namespace_key,
            is_admin=True,
            extensions=(
                {"project_controls_enabled": self.rollout_enabled}
                | ({"project_id": str(self.project_id)} if context and self.project_id else {})
            ),
        )


class ProjectAuthoringAuthorizer(RecordingAuthorizer):
    binding_target_authorization = True

    def __init__(self, allowed: set[str]) -> None:
        super().__init__(rollout_enabled=True)
        self.allowed = allowed
        self.can_read_org = True

    async def resolve_identity(self, request: Request, operation: Operation) -> Principal:
        return Principal(
            namespace_key="default", extensions={"project_controls_enabled": self.rollout_enabled}
        )

    async def authorize(
        self,
        request: Request,
        operation: Operation,
        context: dict[str, Any] | None = None,
    ) -> Principal:
        if operation in {Operation.PROJECT_CONTROLS_CREATE, Operation.PROJECT_CONTROLS_UPDATE}:
            assert context is not None
            if not set(context["project_ids"]) <= self.allowed:
                raise ForbiddenError(
                    error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                    detail="Project authoring denied.",
                )
        if operation == Operation.PROJECT_CONTROLS_SHARE:
            assert context is not None
            if not (
                set(context["current_project_ids"]) & self.allowed
                and set(context["changed_project_ids"]) <= self.allowed
            ):
                raise ForbiddenError(
                    error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                    detail="Project sharing denied.",
                )
        if operation == Operation.CONTROLS_READ and not self.can_read_org:
            raise ForbiddenError(
                error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                detail="Organization control read denied.",
            )
        return await super().authorize(request, operation, context)


def test_project_authoring_uses_every_stored_project(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    project_ids = sorted(str(uuid.uuid4()) for _ in range(2))
    data = canonicalize_control_payload(deepcopy(VALID_CONTROL_PAYLOAD))
    create_request = {"name": "shared-control", "data": data, "project_ids": project_ids}
    authorizer = ProjectAuthoringAuthorizer({project_ids[0]})
    set_authorizer(authorizer)
    assert client.put("/api/v1/controls", json=create_request).status_code == 403

    authorizer.allowed.update(project_ids)
    created = client.put("/api/v1/controls", json=create_request)
    assert created.status_code == 200, created.text
    control_url = f"/api/v1/controls/{created.json()['control_id']}"
    assert client.get(control_url).json()["is_global"] is False

    authorizer.allowed.remove(project_ids[1])
    denied = client.patch(control_url, json={"name": "edited", "project_ids": [project_ids[0]]})
    assert denied.status_code == 403
    assert client.put(f"{control_url}/data", json={"data": data}).status_code == 403
    assert client.delete(control_url, params={"force": True}).status_code == 403
    authorizer.allowed.update(project_ids)
    response = client.patch(control_url, json={"name": "edited"})
    assert response.status_code == 200, response.text
    assert response.json()["name"] == "edited"
    assert (Operation.PROJECT_CONTROLS_UPDATE, {"project_ids": project_ids}) in authorizer.calls


def test_project_control_read_and_delete_require_the_stored_scope(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    project_a, project_b, other_project = [uuid.uuid4() for _ in range(3)]
    project_ids = [str(project_a), str(project_b)]
    authorizer = ProjectAuthoringAuthorizer(set(project_ids))
    set_authorizer(authorizer)
    control_id = _create_shared_control(client, name="scoped", project_ids=project_ids)
    url = f"/api/v1/controls/{control_id}"
    stream_id = str(uuid.uuid4())
    params = {"attachment_target_type": "log_stream", "attachment_target_id": stream_id}
    binding = {"control_id": control_id, "target_type": "log_stream", "target_id": stream_id}

    # A project reader can load the details from an eligible stream without edit rights.
    authorizer.allowed.clear()
    authorizer.project_id = project_a
    assert client.get(url).status_code == 404
    assert client.get(url, params=params).json()["is_global"] is False
    assert client.get(f"{url}/data", params=params).status_code == 200
    assert client.get(f"{url}/versions", params=params).status_code == 200
    assert client.get(f"{url}/versions/1", params=params).status_code == 200
    assert client.get(url, params={"attachment_target_id": stream_id}).status_code == 422
    authorizer.project_id = other_project
    assert client.get(url, params=params).status_code == 404
    assert client.put("/api/v1/control-bindings/by-key", json=binding).status_code == 404
    authorizer.project_id = project_a
    authorizer.target_namespace_key = "different"
    assert client.get(url, params=params).status_code == 403
    authorizer.target_namespace_key = "default"

    authorizer.allowed.add(str(project_a))
    assert client.get(url).status_code == 200
    assert client.delete(url, params={"force": True}).status_code == 403
    assert client.put("/api/v1/control-bindings/by-key", json=binding).status_code == 200
    authorizer.allowed.update(project_ids)
    assert client.delete(url).status_code == 409

    # A stale upstream grant must not enable the Phase 2 path.
    authorizer.rollout_enabled = False
    assert client.get(url, params=params).status_code == 404
    assert client.delete(url, params={"force": True}).status_code == 404
    authorizer.rollout_enabled = True

    deleted = client.delete(url, params={"force": True})
    assert deleted.status_code == 200, deleted.text
    assert client.get(url).status_code == 404
    assert client.get(f"{url}/versions").status_code == 200
    bindings = client.get("/api/v1/control-bindings", params=binding)
    assert bindings.json()["bindings"] == []


@pytest.mark.parametrize("local_flag_enabled", [False, True], ids=["flag-off", "stale-grant"])
def test_project_creation_requires_the_flag_on_both_services(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, local_flag_enabled: bool
) -> None:
    # Given: Orbit can authorize project creation, but its grant lacks an enabled rollout.
    if local_flag_enabled:
        monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    else:
        monkeypatch.delenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", raising=False)
    project_id = str(uuid.uuid4())
    authorizer = ProjectAuthoringAuthorizer({project_id})
    authorizer.rollout_enabled = False
    set_authorizer(authorizer)
    data = canonicalize_control_payload(deepcopy(VALID_CONTROL_PAYLOAD))

    # When: the caller asks to create a project control.
    response = client.put(
        "/api/v1/controls",
        json={"name": "would-be-shared", "data": data, "project_ids": [project_id]},
    )

    # Then: the request is denied without falling back to organization-level creation.
    assert response.status_code == 403, response.text
    assert response.json()["error_code"] == ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES
    assert (Operation.CONTROLS_CREATE, None) not in authorizer.calls
    project_create = (Operation.PROJECT_CONTROLS_CREATE, {"project_ids": [project_id]})
    assert (project_create in authorizer.calls) == local_flag_enabled


def _create_shared_control(client: TestClient, *, name: str, project_ids: list[str]) -> int:
    data = canonicalize_control_payload(deepcopy(VALID_CONTROL_PAYLOAD))
    response = client.put(
        "/api/v1/controls", json={"name": name, "data": data, "project_ids": project_ids}
    )
    assert response.status_code == 200, response.text
    return int(response.json()["control_id"])


@pytest.mark.parametrize("local_flag_enabled", [False, True], ids=["flag-off", "stale-grant"])
def test_project_sharing_requires_the_flag_on_both_services(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, local_flag_enabled: bool
) -> None:
    # Given: a shared control created while both services had the feature enabled.
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    project_id = str(uuid.uuid4())
    authorizer = ProjectAuthoringAuthorizer({project_id})
    set_authorizer(authorizer)
    control_id = _create_shared_control(client, name="shared", project_ids=[project_id])
    if local_flag_enabled:
        authorizer.rollout_enabled = False
    else:
        monkeypatch.delenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES")

    # When: the caller opens the sharing settings after the rollout state changes.
    response = client.get(f"/api/v1/controls/{control_id}/projects")

    # Then: sharing is unavailable even though the caller can manage the project.
    assert response.status_code == 403, response.text
    assert response.json()["detail"] == "Project sharing is unavailable."


def test_sharing_requires_changed_projects_and_blocks_disabled_bindings(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    project_a, project_b, project_c = [str(uuid.uuid4()) for _ in range(3)]
    authorizer = ProjectAuthoringAuthorizer({project_a, project_b})
    set_authorizer(authorizer)
    control_id = _create_shared_control(
        client, name="shared-control", project_ids=[project_a, project_b]
    )
    url = f"/api/v1/controls/{control_id}/projects"
    authorizer.allowed.remove(project_b)
    assert client.get(url).json() == {"project_ids": sorted([project_a, project_b]), "version": 1}
    add_c = {"project_ids": [project_a, project_b, project_c], "expected_version": 1}
    assert client.put(url, json=add_c).status_code == 403
    authorizer.allowed.add(project_c)
    assert client.put(url, json=add_c).status_code == 200
    assert client.put(url, json=add_c).status_code == 409

    target = {"control_id": control_id, "target_type": "log_stream", "target_id": str(uuid.uuid4())}
    authorizer.project_id = uuid.UUID(project_a)
    attach = client.put("/api/v1/control-bindings/by-key", json={**target, "enabled": False})
    assert attach.status_code == 200, attach.text
    retained_target = {**target, "target_id": str(uuid.uuid4())}
    authorizer.project_id = uuid.UUID(project_b)
    retained_attachment = client.put("/api/v1/control-bindings/by-key", json=retained_target)
    assert retained_attachment.status_code == 200, retained_attachment.text
    remove_a = {"project_ids": [project_b, project_c], "expected_version": 2}
    assert client.put(url, json=remove_a).status_code == 409
    authorizer.project_id = uuid.UUID(project_a)
    assert client.post("/api/v1/control-bindings/by-key:delete", json=target).status_code == 200
    removed = client.put(url, json=remove_a)
    assert removed.status_code == 200, removed.text
    assert removed.json() == {"project_ids": sorted([project_b, project_c]), "version": 3}
    authorizer.project_id = uuid.UUID(project_b)
    retained = client.get("/api/v1/control-bindings", params=retained_target)
    assert retained.status_code == 200, retained.text
    assert retained.json()["bindings"][0]["enabled"] is True


def test_stream_catalog_filters_scope_before_count_and_pagination(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    project_a, project_b = str(uuid.uuid4()), str(uuid.uuid4())
    authorizer = ProjectAuthoringAuthorizer({project_a, project_b})
    authorizer.project_id = uuid.UUID(project_a)
    set_authorizer(authorizer)
    org_id = _create_control(client)
    eligible_id = _create_shared_control(client, name="available-control", project_ids=[project_a])
    _create_shared_control(client, name="hidden-control", project_ids=[project_b])
    params = {
        "eligible_for_target": "true",
        "attachment_target_type": "log_stream",
        "attachment_target_id": str(uuid.uuid4()),
        "include_attachments": "true",
        "limit": "1",
    }
    response = client.get("/api/v1/controls", params=params)
    assert response.status_code == 200, response.text
    page = response.json()
    assert [(row["id"], row["is_global"]) for row in page["controls"]] == [(eligible_id, False)]
    assert page["controls"][0]["attachments"]["targets"] == []
    assert page["pagination"]["total"] == 2
    next_page = client.get(
        "/api/v1/controls", params={**params, "cursor": page["pagination"]["next_cursor"]}
    ).json()
    assert [row["id"] for row in next_page["controls"]] == [org_id]
    authorizer.can_read_org = False
    scoped_page = client.get("/api/v1/controls", params=params).json()
    assert [row["id"] for row in scoped_page["controls"]] == [eligible_id]
    assert scoped_page["pagination"]["total"] == 1


@pytest.mark.parametrize(
    ("include_target", "status", "detail"),
    [
        (False, 422, "A stream target is required for the eligible control catalog."),
        (True, 403, "The authorization provider did not resolve the stream project."),
    ],
    ids=["missing-target", "missing-project-grant"],
)
def test_eligible_stream_catalog_requires_a_resolved_project(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    include_target: bool,
    status: int,
    detail: str,
) -> None:
    # Given: rollout is enabled, but the authorizer has no project for the target.
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    set_authorizer(ProjectAuthoringAuthorizer(set()))
    params = {"eligible_for_target": "true"}
    if include_target:
        params.update(attachment_target_type="log_stream", attachment_target_id=str(uuid.uuid4()))

    # When: the caller requests the eligible stream catalog.
    response = client.get("/api/v1/controls", params=params)

    # Then: an incomplete stream context returns an error.
    assert response.status_code == status, response.text
    assert response.json()["detail"] == detail


def test_stale_stream_grant_does_not_expose_org_catalog(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Given: the caller can access a stream, but its grant has the rollout disabled.
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    authorizer = ProjectAuthoringAuthorizer(set())
    authorizer.project_id = uuid.uuid4()
    authorizer.rollout_enabled = False
    authorizer.can_read_org = False
    set_authorizer(authorizer)

    # When: the caller requests controls eligible for that stream.
    response = client.get(
        "/api/v1/controls",
        params={
            "eligible_for_target": "true",
            "attachment_target_type": "log_stream",
            "attachment_target_id": str(uuid.uuid4()),
        },
    )

    # Then: the fallback still requires organization-level read permission.
    assert response.status_code == 403, response.text
    assert response.json()["detail"] == "Organization control read denied."


def _agent_payload(
    agent_name: str,
    *,
    target_type: str | None = None,
    target_id: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "agent": {
            "agent_name": agent_name,
            "agent_description": "",
            "agent_version": "1.0",
        },
        "steps": [],
    }
    if target_type is not None:
        payload["target_type"] = target_type
    if target_id is not None:
        payload["target_id"] = target_id
    return payload


def _register_agent(
    client: TestClient,
    agent_name: str,
    *,
    target_type: str | None = None,
    target_id: str | None = None,
) -> dict[str, Any]:
    resp = client.post(
        "/api/v1/agents/initAgent",
        json=_agent_payload(agent_name, target_type=target_type, target_id=target_id),
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def _create_control(client: TestClient, *, name: str | None = None) -> int:
    payload = canonicalize_control_payload(deepcopy(VALID_CONTROL_PAYLOAD))
    resp = client.put(
        "/api/v1/controls",
        json={"name": name or f"control-{uuid.uuid4().hex[:12]}", "data": payload},
    )
    assert resp.status_code == 200, resp.text
    return int(resp.json()["control_id"])


def _bind(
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


def _attach_direct(client: TestClient, agent_name: str, control_id: int) -> None:
    resp = client.post(f"/api/v1/agents/{agent_name}/controls/{control_id}")
    assert resp.status_code == 200, resp.text


def _list_effective_via_get(
    client: TestClient,
    agent_name: str,
    *,
    target_type: str | None = None,
    target_id: str | None = None,
) -> list[int]:
    params: dict[str, Any] = {}
    if target_type is not None:
        params["target_type"] = target_type
    if target_id is not None:
        params["target_id"] = target_id
    resp = client.get(f"/api/v1/agents/{agent_name}/controls", params=params or None)
    assert resp.status_code == 200, resp.text
    return [c["id"] for c in resp.json()["controls"]]


# ---------------------------------------------------------------------------
# initAgent contract.
# ---------------------------------------------------------------------------


def test_init_agent_with_target_merges_direct_and_target_controls(
    client: TestClient,
) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    direct_id = _create_control(client)
    target_id_ctrl = _create_control(client)

    # Pre-existing binding before the agent is registered.
    _bind(client, control_id=target_id_ctrl)

    # Agent registers with target context.
    _register_agent(client, agent_name)
    _attach_direct(client, agent_name, direct_id)

    body = _register_agent(client, agent_name, target_type="env", target_id="prod")
    returned_ids = {c["id"] for c in body["controls"]}
    assert returned_ids == {direct_id, target_id_ctrl}


def test_project_control_requires_an_eligible_project_grant(
    client: TestClient, db_engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    project_id = uuid.uuid4()
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    control_id = _create_control(client)
    _register_agent(client, agent_name)
    _attach_direct(client, agent_name, control_id)
    with db_engine.begin() as conn:
        conn.execute(
            Control.__table__.update().where(Control.id == control_id).values(is_global=False)
        )
        conn.execute(
            controls_projects.insert().values(
                namespace_key="default", control_id=control_id, project_id=project_id
            )
        )

    attach_request = {"control_id": control_id, "target_type": "env", "target_id": "prod"}
    attach_url = "/api/v1/control-bindings/by-key"
    set_authorizer(RecordingAuthorizer(project_id=uuid.uuid4(), rollout_enabled=True))
    assert client.put(attach_url, json=attach_request).status_code == 404
    assert _list_effective_via_get(client, agent_name) == []

    set_authorizer(RecordingAuthorizer(project_id=project_id, rollout_enabled=True))
    assert client.put(attach_url, json=attach_request).status_code == 200
    assert _list_effective_via_get(client, agent_name, target_type="env", target_id="prod") == [
        control_id
    ]

    set_authorizer(RecordingAuthorizer())
    assert _list_effective_via_get(client, agent_name, target_type="env", target_id="prod") == []

    with db_engine.begin() as conn:
        conn.execute(
            controls_projects.delete().where(
                controls_projects.c.namespace_key == "default",
                controls_projects.c.control_id == control_id,
                controls_projects.c.project_id == project_id,
            )
        )
    set_authorizer(RecordingAuthorizer(project_id=project_id, rollout_enabled=True))
    assert _list_effective_via_get(client, agent_name, target_type="env", target_id="prod") == []


def test_init_agent_newly_created_with_target_picks_up_pre_existing_bindings(
    client: TestClient,
) -> None:
    """Bindings can pre-exist the agent row.

    A binding for ``(env, prod)`` is created first; when the agent
    registers for the first time with that target context, the response
    must already include the bound control rather than the empty list
    that the create branch used to short-circuit to.
    """
    pre_existing = _create_control(client)
    _bind(client, control_id=pre_existing)

    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    body = _register_agent(client, agent_name, target_type="env", target_id="prod")
    assert body["created"] is True
    returned_ids = [c["id"] for c in body["controls"]]
    assert returned_ids == [pre_existing]


def test_init_agent_partial_target_pair_rejected(client: TestClient) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    payload = _agent_payload(agent_name)
    payload["target_type"] = "env"  # target_id omitted
    resp = client.post("/api/v1/agents/initAgent", json=payload)
    assert resp.status_code == 422


def test_init_agent_with_target_requires_target_read_authorization(
    client: TestClient,
) -> None:
    authorizer = RecordingAuthorizer()
    set_authorizer(authorizer)
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"

    body = _register_agent(client, agent_name, target_type="env", target_id="prod")

    assert body["created"] is True
    assert (
        Operation.CONTROL_BINDINGS_READ,
        {"target_type": "env", "target_id": "prod"},
    ) in authorizer.calls


# ---------------------------------------------------------------------------
# GET /agents/{name}/controls contract.
# ---------------------------------------------------------------------------


def test_get_agent_controls_with_target_matches_init_agent_response(
    client: TestClient,
) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    direct_id = _create_control(client)
    target_id_ctrl = _create_control(client)
    _attach_direct(client, agent_name, direct_id)
    _bind(client, control_id=target_id_ctrl)

    init_body = _register_agent(client, agent_name, target_type="env", target_id="prod")
    init_ids = sorted(c["id"] for c in init_body["controls"])

    get_ids = sorted(
        _list_effective_via_get(client, agent_name, target_type="env", target_id="prod")
    )
    assert init_ids == get_ids == sorted([direct_id, target_id_ctrl])


def test_get_agent_controls_partial_target_pair_returns_400(
    client: TestClient,
) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    resp = client.get(
        f"/api/v1/agents/{agent_name}/controls",
        params={"target_type": "env"},  # target_id missing
    )
    assert resp.status_code == 400


def test_get_agent_controls_with_target_requires_target_read_authorization(
    client: TestClient,
) -> None:
    authorizer = RecordingAuthorizer()
    set_authorizer(authorizer)
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)
    authorizer.calls.clear()

    ids = _list_effective_via_get(
        client,
        agent_name,
        target_type="env",
        target_id="prod",
    )

    assert ids == []
    assert (Operation.AGENTS_READ, None) in authorizer.calls
    assert (
        Operation.CONTROL_BINDINGS_READ,
        {"target_type": "env", "target_id": "prod"},
    ) in authorizer.calls


def test_get_agent_controls_rejects_target_namespace_mismatch(
    client: TestClient,
) -> None:
    set_authorizer(RecordingAuthorizer(target_namespace_key="other-ns"))
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    resp = client.get(
        f"/api/v1/agents/{agent_name}/controls",
        params={"target_type": "env", "target_id": "prod"},
    )

    assert resp.status_code == 403, resp.text


def test_get_agent_controls_no_target_omits_target_bindings(
    client: TestClient,
) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    direct_id = _create_control(client)
    target_only = _create_control(client)
    _attach_direct(client, agent_name, direct_id)
    _bind(client, control_id=target_only)

    ids = _list_effective_via_get(client, agent_name)  # no target params
    assert ids == [direct_id]


def test_target_binding_de_duplicated_against_direct_attachment(
    client: TestClient,
) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    shared = _create_control(client)
    _attach_direct(client, agent_name, shared)
    _bind(client, control_id=shared)

    ids = _list_effective_via_get(client, agent_name, target_type="env", target_id="prod")
    assert ids == [shared]


async def _insert_agent_in_namespace(async_db, *, name: str, namespace_key: str) -> None:
    """Insert an Agent row directly so the test can simulate a foreign namespace.

    The default test authorizer returns the default namespace; this helper
    sidesteps the authorizer to seed an agent that the request-time code
    path should not be able to reach.
    """
    from agent_control_server.models import Agent

    async_db.add(Agent(name=name, namespace_key=namespace_key, data={}))
    await async_db.flush()
    await async_db.commit()


@pytest.mark.asyncio
async def test_get_agent_controls_cross_namespace_returns_404(
    client: TestClient, async_db
) -> None:
    """Agent existing only in another namespace must not surface here.

    The merged-resolver contract is namespace-scoped end-to-end; if the
    request-time path resolves the agent only by name it can return 200
    with the wrong/empty control set instead of 404 once duplicate names
    exist across namespaces.
    """
    agent_name = f"foreign-agent-{uuid.uuid4().hex[:12]}"
    await _insert_agent_in_namespace(async_db, name=agent_name, namespace_key="other-ns")

    resp = client.get(f"/api/v1/agents/{agent_name}/controls")
    assert resp.status_code == 404, resp.text


@pytest.mark.asyncio
async def test_agent_association_endpoints_reject_cross_namespace_agent(
    client: TestClient, async_db
) -> None:
    """Agent association endpoints must not act on a cross-namespace agent.

    Even when the FK constraints would prevent a successful write, a
    name-only lookup leaks existence and lets the caller probe foreign
    namespaces. The agent association routes must surface 404 in that
    situation, just like the effective-controls route.
    """
    agent_name = f"foreign-agent-{uuid.uuid4().hex[:12]}"
    await _insert_agent_in_namespace(async_db, name=agent_name, namespace_key="other-ns")

    # Both read and write association routes should 404, not 200.
    list_resp = client.get(f"/api/v1/agents/{agent_name}/policies")
    assert list_resp.status_code == 404, list_resp.text

    delete_resp = client.delete(f"/api/v1/agents/{agent_name}/policies")
    assert delete_resp.status_code == 404, delete_resp.text


def test_disabled_binding_excluded_via_get_endpoint(client: TestClient) -> None:
    agent_name = f"agent-{uuid.uuid4().hex[:12]}"
    _register_agent(client, agent_name)

    bound = _create_control(client)
    _bind(client, control_id=bound, enabled=False)

    ids = _list_effective_via_get(client, agent_name, target_type="env", target_id="prod")
    assert ids == []
