"""HTTP-level coverage for binding endpoints and target authorization."""

from __future__ import annotations

import asyncio
import json
import os
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from agent_control_models.errors import ErrorCode, ErrorReason
from agent_control_server.auth_framework import Operation, Principal, set_authorizer
from agent_control_server.auth_framework import config as auth_config
from agent_control_server.auth_framework.providers import (
    HeaderAuthProvider,
    HttpUpstreamAuthProvider,
)
from agent_control_server.auth_framework.providers.http_upstream import HttpUpstreamConfig
from agent_control_server.errors import APIError, ForbiddenError, NotFoundError
from agent_control_server.models import DEFAULT_NAMESPACE_KEY
from agent_control_server.services.control_bindings import ControlBindingsService
from fastapi.testclient import TestClient
from httpx import Response

from .utils import VALID_CONTROL_PAYLOAD

_BINDINGS_URL = "/api/v1/control-bindings"


@pytest.fixture(
    params=[
        pytest.param(
            "http://orbit.example:8088/internal/auth/agent_control/check_management_access",
            id="us1-http",
        ),
        pytest.param(
            "https://orbit.example:8088/internal/auth/agent_control/check_management_access",
            id="multitenant-https",
        ),
    ]
)
def orbit_upstream_url(request: pytest.FixtureRequest) -> str:
    return str(request.param)


@contextmanager
def _configured_orbit_authorizer(
    monkeypatch: pytest.MonkeyPatch, url: str, upstream_client: httpx.AsyncClient
) -> Iterator[None]:
    """Exercise startup configuration with mocked upstream HTTP, not a manual opt-in."""
    with monkeypatch.context() as env:
        for key in list(os.environ):
            if key.startswith("AGENT_CONTROL_AUTH_UPSTREAM_"):
                env.delenv(key)
        env.setenv("AGENT_CONTROL_AUTH_MODE", "http_upstream")
        env.setenv("AGENT_CONTROL_AUTH_UPSTREAM_URL", url)
        env.setenv("AGENT_CONTROL_RUNTIME_AUTH_MODE", "none")
        with patch(
            "agent_control_server.auth_framework.providers.http_upstream.httpx.AsyncClient",
            return_value=upstream_client,
        ):
            auth_config.configure_auth_from_env()
        try:
            yield
        finally:
            asyncio.run(auth_config.teardown_auth())


@pytest.mark.parametrize(
    "params",
    [
        pytest.param({}, id="no-query-parameters"),
        # These control-only request shapes were observed in the us1 incident.
        pytest.param({"control_id": "33"}, id="incident-control-33"),
        pytest.param({"control_id": "37"}, id="incident-control-37"),
        pytest.param({"control_id": "80"}, id="incident-control-80"),
        pytest.param({"target_type": "log_stream"}, id="type-only"),
        pytest.param({"target_id": "stream-42"}, id="id-only"),
        pytest.param({"target_type": "", "target_id": "stream-42"}, id="empty-type"),
        pytest.param({"target_type": " \t", "target_id": "stream-42"}, id="whitespace-type"),
        pytest.param({"target_type": "log_stream", "target_id": ""}, id="empty-id"),
        pytest.param({"target_type": "log_stream", "target_id": " \t"}, id="whitespace-id"),
        pytest.param({"target_type": "", "target_id": ""}, id="both-empty"),
        pytest.param({"control_id": "37", "target_type": "log_stream"}, id="control-and-type"),
        pytest.param({"control_id": "37", "target_id": "stream-42"}, id="control-and-id"),
        pytest.param({"limit": "1", "cursor": "2"}, id="pagination-without-target"),
        pytest.param(
            {"control_id": "37", "limit": "1", "cursor": "2"},
            id="control-and-pagination-without-target",
        ),
        pytest.param(
            {"targetType": "log_stream", "targetId": "stream-42"},
            id="unsupported-camel-case-parameters",
        ),
    ],
)
def test_target_required_binding_list_rejects_incomplete_queries_locally(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    orbit_upstream_url: str,
    params: dict[str, str],
) -> None:
    # Given: the deployment's startup configuration and Orbit's observed rejection.
    upstream_requests: list[httpx.Request] = []
    storage = AsyncMock()
    monkeypatch.setattr(ControlBindingsService, "list_bindings", storage)

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_requests.append(request)
        return httpx.Response(
            400,
            json={"detail": "Operation 'control_bindings.read' requires target context."},
        )

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: the caller lists bindings without both non-empty target parameters.
        response = client.get(_BINDINGS_URL, params=params)

    # Then: invalid target query shapes are rejected before the upstream call.
    assert response.status_code == 422, response.text
    assert response.json()["error_code"] == "VALIDATION_ERROR"
    assert response.json()["detail"]
    assert upstream_requests == []
    storage.assert_not_awaited()


@pytest.mark.parametrize("target_type", ["log_stream", "agent_stream"])
def test_binding_list_accepts_supported_target_values(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    orbit_upstream_url: str,
    target_type: str,
) -> None:
    # Given: a supported target type and a UUIDv4 target identifier.
    target_id = str(uuid.uuid4())
    payloads: list[dict[str, Any]] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        payloads.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "namespace_key": DEFAULT_NAMESPACE_KEY,
                "target_type": target_type,
                "target_id": target_id,
            },
        )

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: the caller lists bindings for that target.
        response = client.get(
            _BINDINGS_URL,
            params={"target_type": target_type, "target_id": target_id},
        )

    # Then: the valid target pair is delegated to Orbit unchanged.
    assert response.status_code == 200, response.text
    assert payloads == [
        {
            "operation": Operation.CONTROL_BINDINGS_READ.value,
            "context": {"target_type": target_type, "target_id": target_id},
        }
    ]


@pytest.mark.parametrize(
    ("params", "expected_detail"),
    [
        pytest.param(
            {"target_type": "environment", "target_id": str(uuid.uuid4())},
            "target_type must be either 'log_stream' or 'agent_stream'.",
            id="unsupported-target-type",
        ),
        pytest.param(
            {"target_type": "log_stream", "target_id": "not-a-uuid"},
            "target_id must be a valid UUID version 4.",
            id="malformed-target-id",
        ),
        pytest.param(
            {"target_type": "agent_stream", "target_id": str(uuid.UUID(int=1, version=1))},
            "target_id must be a valid UUID version 4.",
            id="non-v4-target-id",
        ),
    ],
)
def test_binding_list_invalid_target_values_reject_before_orbit(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    orbit_upstream_url: str,
    params: dict[str, str],
    expected_detail: str,
) -> None:
    # Given: a target query with a value outside the Orbit management contract.
    upstream_requests: list[httpx.Request] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_requests.append(request)
        return httpx.Response(200, json={"namespace_key": DEFAULT_NAMESPACE_KEY})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: the caller lists bindings using that invalid target.
        response = client.get(_BINDINGS_URL, params=params)

    # Then: Agent Control returns a clear validation error without contacting Orbit.
    assert response.status_code == 422, response.text
    assert response.json()["error_code"] == "VALIDATION_ERROR"
    assert response.json()["detail"] == expected_detail
    assert "hint" in response.json()
    assert upstream_requests == []


def test_clone_and_bind_query_only_target_does_not_reach_orbit_binding_check(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, orbit_upstream_url: str
) -> None:
    # Given: the incident's query-only request and an Orbit-style missing-target rejection.
    operations: list[str] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        operation = json.loads(request.content)["operation"]
        operations.append(operation)
        if operation == Operation.CONTROL_BINDINGS_WRITE.value:
            return httpx.Response(400, json={"detail": "Target context is required."})
        return httpx.Response(200, json={"namespace_key": DEFAULT_NAMESPACE_KEY})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: target identifiers appear in the URL but no JSON body is sent.
        response = client.post(
            "/api/v1/controls/342/clone-and-bind",
            params={"target_type": "log_stream", "target_id": str(uuid.uuid4())},
        )

    # Then: Agent Control reports a client error before the binding authorization call.
    assert response.status_code == 422, response.text
    assert response.json()["error_code"] == "VALIDATION_ERROR"
    assert "target_binding" in response.json()["hint"]
    assert operations == [Operation.CONTROLS_CREATE.value, Operation.CONTROLS_READ.value]


def test_clone_and_bind_valid_target_still_requires_orbit_binding_grant(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, orbit_upstream_url: str
) -> None:
    # Given: a valid nested target body and a binding-write denial from Orbit.
    control_id = _create_control(client)
    target_id = str(uuid.uuid4())
    payloads: list[dict[str, Any]] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        payloads.append(payload)
        if payload["operation"] == Operation.CONTROL_BINDINGS_WRITE.value:
            return httpx.Response(403, json={"detail": "Binding denied."})
        return httpx.Response(200, json={"namespace_key": DEFAULT_NAMESPACE_KEY})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: a caller tries to bind a clone to that target.
        response = client.post(
            f"/api/v1/controls/{control_id}/clone-and-bind",
            json={"target_binding": {"target_type": "log_stream", "target_id": target_id}},
        )

    # Then: the target reaches Orbit and the denial remains a 403.
    assert response.status_code == 403, response.text
    assert [payload["operation"] for payload in payloads] == [
        Operation.CONTROLS_CREATE.value,
        Operation.CONTROLS_READ.value,
        Operation.CONTROL_BINDINGS_WRITE.value,
    ]
    assert payloads[-1]["context"] == {"target_type": "log_stream", "target_id": target_id}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("PUT", _BINDINGS_URL),
        ("PATCH", f"{_BINDINGS_URL}/by-key"),
        ("PUT", f"{_BINDINGS_URL}/by-key"),
        ("POST", f"{_BINDINGS_URL}/by-key:delete"),
    ],
)
def test_binding_write_missing_body_target_rejects_before_orbit(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    orbit_upstream_url: str,
    method: str,
    path: str,
) -> None:
    # Given: a body-bearing binding route and Orbit's missing-target rejection.
    upstream_requests: list[httpx.Request] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_requests.append(request)
        return httpx.Response(400, json={"detail": "Target context is required."})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: control_id is supplied without the required target pair.
        response = client.request(method, path, json={"control_id": 1})

    # Then: the request is rejected locally as invalid client input.
    assert response.status_code == 422, response.text
    assert response.json()["error_code"] == "VALIDATION_ERROR"
    assert upstream_requests == []


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("PUT", _BINDINGS_URL),
        ("PATCH", f"{_BINDINGS_URL}/by-key"),
        ("PUT", f"{_BINDINGS_URL}/by-key"),
        ("POST", f"{_BINDINGS_URL}/by-key:delete"),
    ],
)
def test_binding_write_invalid_target_precedes_authentication(
    unauthenticated_client: TestClient,
    method: str,
    path: str,
) -> None:
    # Target-shape errors precede auth; a complete target still requires credentials.
    invalid = unauthenticated_client.request(method, path, json={"control_id": 1})
    valid = unauthenticated_client.request(
        method,
        path,
        json={"control_id": 1, "target_type": "log_stream", "target_id": "stream-42"},
    )

    assert invalid.status_code == 422, invalid.text
    assert valid.status_code == 401, valid.text


@pytest.mark.parametrize(
    "body",
    [
        pytest.param(b"{", id="malformed-json"),
        pytest.param(b"[]", id="non-object-json"),
    ],
)
def test_binding_write_invalid_json_shape_rejects_before_orbit(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    orbit_upstream_url: str,
    body: bytes,
) -> None:
    # FastAPI rejects malformed JSON; the context builder rejects non-object JSON.
    upstream_requests: list[httpx.Request] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_requests.append(request)
        return httpx.Response(400, json={"detail": "Target context is required."})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        response = client.put(
            _BINDINGS_URL,
            content=body,
            headers={"Content-Type": "application/json"},
        )

    assert response.status_code == 422, response.text
    assert response.json()["error_code"] == "VALIDATION_ERROR"
    assert upstream_requests == []


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("PUT", _BINDINGS_URL),
        ("PATCH", f"{_BINDINGS_URL}/by-key"),
        ("PUT", f"{_BINDINGS_URL}/by-key"),
        ("POST", f"{_BINDINGS_URL}/by-key:delete"),
    ],
)
@pytest.mark.parametrize("body_shape", ["no-body", "text-plain"])
def test_binding_write_unparsed_body_returns_client_error_before_orbit(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    orbit_upstream_url: str,
    method: str,
    path: str,
    body_shape: str,
) -> None:
    # FastAPI leaves these bodies unparsed before the auth context builder runs.
    upstream_requests: list[httpx.Request] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_requests.append(request)
        return httpx.Response(400, json={"detail": "Target context is required."})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        kwargs: dict[str, Any] = {}
        if body_shape == "text-plain":
            kwargs = {"content": b"{", "headers": {"Content-Type": "text/plain"}}
        response = client.request(
            method,
            path,
            params={"target_type": "log_stream", "target_id": "stream-42"},
            **kwargs,
        )

    assert response.status_code == 422, response.text
    assert response.json()["error_code"] == "VALIDATION_ERROR"
    assert upstream_requests == []


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("PUT", _BINDINGS_URL),
        ("PATCH", f"{_BINDINGS_URL}/by-key"),
        ("PUT", f"{_BINDINGS_URL}/by-key"),
        ("POST", f"{_BINDINGS_URL}/by-key:delete"),
    ],
)
def test_binding_write_valid_target_preserves_orbit_denial(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    orbit_upstream_url: str,
    method: str,
    path: str,
) -> None:
    # Given: a complete target pair and a permission denial from Orbit.
    target_id = str(uuid.uuid4())
    payloads: list[dict[str, Any]] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        payloads.append(json.loads(request.content))
        return httpx.Response(403, json={"detail": "Binding denied."})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: the caller sends a valid body to the binding route.
        response = client.request(
            method,
            path,
            json={"target_type": "log_stream", "target_id": target_id, "control_id": 1},
        )

    # Then: the target pair reaches Orbit and its denial is not converted to 422.
    assert response.status_code == 403, response.text
    assert payloads == [
        {
            "operation": Operation.CONTROL_BINDINGS_WRITE.value,
            "context": {"target_type": "log_stream", "target_id": target_id},
        }
    ]


def test_orbit_binding_list_pagination_keeps_target_filter(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, orbit_upstream_url: str
) -> None:
    # Given: two controls on one target and a binding on a different target.
    control_id = _create_control(client)
    other_control_id = _create_control(client)
    target_id = str(uuid.uuid4())
    expected_ids = [
        _create_binding(
            client, control_id=control_id, target_type="log_stream", target_id=target_id
        )["binding_id"]
        for control_id in (control_id, other_control_id)
    ]
    _create_binding(
        client, control_id=control_id, target_type="log_stream", target_id=str(uuid.uuid4())
    )
    upstream_payloads: list[dict[str, Any]] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_payloads.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "namespace_key": DEFAULT_NAMESPACE_KEY,
                "target_type": "log_stream",
                "target_id": target_id,
            },
        )

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    params = {
        "target_type": "log_stream",
        "target_id": target_id,
        "limit": "1",
    }
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: both page requests retain the target.
        first = client.get(_BINDINGS_URL, params=params)
        assert first.status_code == 200, first.text
        cursor = first.json()["pagination"]["next_cursor"]
        assert cursor is not None
        second = client.get(_BINDINGS_URL, params={**params, "cursor": cursor})

    # Then: each page is authorized and neither unrelated binding leaks into it.
    assert second.status_code == 200, second.text
    ids = [page.json()["bindings"][0]["id"] for page in (first, second)]
    assert ids == sorted(expected_ids, reverse=True)
    assert first.json()["pagination"]["total"] == 2
    assert second.json()["pagination"]["has_more"] is False
    assert upstream_payloads == [
        {
            "operation": Operation.CONTROL_BINDINGS_READ.value,
            "context": {"target_type": "log_stream", "target_id": target_id},
        }
    ] * 2


def test_orbit_binding_list_with_no_matches_is_successful(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, orbit_upstream_url: str
) -> None:
    # Given: a valid authorized target with no bindings, not missing target context.
    target_id = str(uuid.uuid4())
    upstream_requests: list[httpx.Request] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_requests.append(request)
        return httpx.Response(
            200,
            json={
                "namespace_key": DEFAULT_NAMESPACE_KEY,
                "target_type": "log_stream",
                "target_id": target_id,
            },
        )

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: the complete target is supplied without an optional control filter.
        response = client.get(
            _BINDINGS_URL, params={"target_type": "log_stream", "target_id": target_id}
        )

    # Then: zero matching bindings is a normal empty page, not a validation failure.
    assert response.status_code == 200, response.text
    assert response.json()["bindings"] == []
    assert response.json()["pagination"]["total"] == 0
    assert response.json()["pagination"]["has_more"] is False
    assert len(upstream_requests) == 1


def test_target_required_binding_list_forwards_target_and_keeps_control_filter(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, orbit_upstream_url: str
) -> None:
    # Given: two bindings on one target and another target using the same control.
    control_id = _create_control(client)
    other_control_id = _create_control(client)
    target_id = str(uuid.uuid4())
    matching_id = _create_binding(
        client, control_id=control_id, target_type="log_stream", target_id=target_id
    )["binding_id"]
    _create_binding(
        client, control_id=other_control_id, target_type="log_stream", target_id=target_id
    )
    _create_binding(
        client, control_id=control_id, target_type="log_stream", target_id=str(uuid.uuid4())
    )
    upstream_payloads: list[dict[str, Any]] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_payloads.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "namespace_key": DEFAULT_NAMESPACE_KEY,
                "target_type": "log_stream",
                "target_id": target_id,
            },
        )

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    with _configured_orbit_authorizer(monkeypatch, orbit_upstream_url, upstream_client):
        # When: the caller lists a control's bindings within an authorized target.
        response = client.get(
            _BINDINGS_URL,
            params={"target_type": "log_stream", "target_id": target_id, "control_id": control_id},
        )

    # Then: authorization receives the target and storage applies both filters.
    assert response.status_code == 200, response.text
    assert [binding["id"] for binding in response.json()["bindings"]] == [matching_id]
    assert upstream_payloads == [
        {
            "operation": Operation.CONTROL_BINDINGS_READ.value,
            "context": {"target_type": "log_stream", "target_id": target_id},
        }
    ]


def test_generic_http_upstream_keeps_namespace_wide_binding_lists(client: TestClient) -> None:
    # Given: a generic upstream with independent identity resolution.
    upstream_payloads: list[dict[str, Any]] = []

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        upstream_payloads.append(json.loads(request.content))
        return httpx.Response(200, json={"namespace_key": DEFAULT_NAMESPACE_KEY})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    set_authorizer(
        HttpUpstreamAuthProvider(
            HttpUpstreamConfig(
                url="https://auth.example/check",
                identity_url="https://auth.example/identity",
            ),
            client=upstream_client,
        )
    )

    # When: the caller lists bindings without a target.
    response = client.get(_BINDINGS_URL)

    # Then: configuring an identity URL alone does not require target-scoped lists.
    assert response.status_code == 200, response.text
    assert upstream_payloads == [{"operation": Operation.CONTROL_BINDINGS_READ.value}]


@pytest.mark.parametrize("status", [401, 403, 404])
def test_target_required_binding_list_preserves_upstream_denials(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, status: int
) -> None:
    # Given: a complete target whose upstream authorization is denied.
    target_id = str(uuid.uuid4())
    payloads: list[dict[str, Any]] = []
    storage = AsyncMock()
    monkeypatch.setattr(ControlBindingsService, "list_bindings", storage)

    def upstream_auth(request: httpx.Request) -> httpx.Response:
        payloads.append(json.loads(request.content))
        return httpx.Response(status)

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    set_authorizer(
        HttpUpstreamAuthProvider(
            HttpUpstreamConfig(
                url="https://orbit.example/internal/auth/agent_control/check_management_access",
                binding_list_requires_target=True,
            ),
            client=upstream_client,
        )
    )

    # When: the caller provides both target parameters.
    response = client.get(
        _BINDINGS_URL, params={"target_type": "log_stream", "target_id": target_id}
    )

    # Then: validation does not replace permission checks or read any bindings.
    assert response.status_code == status, response.text
    assert payloads == [
        {
            "operation": Operation.CONTROL_BINDINGS_READ.value,
            "context": {"target_type": "log_stream", "target_id": target_id},
        }
    ]
    storage.assert_not_awaited()


def test_target_required_binding_list_rejects_a_mismatched_grant(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Given: a successful upstream response granting a different target.
    target_id = str(uuid.uuid4())
    storage = AsyncMock()
    monkeypatch.setattr(ControlBindingsService, "list_bindings", storage)
    upstream_client = httpx.AsyncClient(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(
                200,
                json={
                    "namespace_key": DEFAULT_NAMESPACE_KEY,
                    "target_type": "log_stream",
                    "target_id": str(uuid.uuid4()),
                },
            )
        )
    )
    set_authorizer(
        HttpUpstreamAuthProvider(
            HttpUpstreamConfig(
                url="https://orbit.example/internal/auth/agent_control/check_management_access",
                binding_list_requires_target=True,
            ),
            client=upstream_client,
        )
    )

    # When: the caller lists bindings for the original target.
    response = client.get(
        _BINDINGS_URL, params={"target_type": "log_stream", "target_id": target_id}
    )

    # Then: an upstream 200 cannot grant access to another target's bindings.
    assert response.status_code == 403, response.text
    assert response.json()["error_code"] == "AUTH_INSUFFICIENT_PRIVILEGES"
    storage.assert_not_awaited()


def _create_control(client: TestClient, name: str | None = None) -> int:
    payload = {
        "name": name or f"control-{uuid.uuid4().hex[:12]}",
        "data": VALID_CONTROL_PAYLOAD,
    }
    resp = client.put("/api/v1/controls", json=payload)
    assert resp.status_code == 200, resp.text
    return int(resp.json()["control_id"])


def _create_binding(
    client: TestClient,
    *,
    control_id: int,
    target_type: str = "env",
    target_id: str = "prod",
    enabled: bool = True,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "target_type": target_type,
        "target_id": target_id,
        "control_id": control_id,
        "enabled": enabled,
    }
    resp = client.put(_BINDINGS_URL, json=body)
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_create_binding_returns_id(client: TestClient) -> None:
    control_id = _create_control(client)
    body = _create_binding(client, control_id=control_id)
    assert isinstance(body["binding_id"], int)


def test_create_binding_with_unknown_control_returns_404(
    client: TestClient,
) -> None:
    resp = client.put(
        _BINDINGS_URL,
        json={
            "target_type": "env",
            "target_id": "prod",
            "control_id": 999_999,
        },
    )
    assert resp.status_code == 404
    assert resp.json()["error_code"] == "CONTROL_NOT_FOUND"


def test_create_duplicate_binding_returns_409(client: TestClient) -> None:
    control_id = _create_control(client)
    _create_binding(client, control_id=control_id)
    resp = client.put(
        _BINDINGS_URL,
        json={
            "target_type": "env",
            "target_id": "prod",
            "control_id": control_id,
        },
    )
    assert resp.status_code == 409
    assert resp.json()["error_code"] == "CONTROL_BINDING_CONFLICT"


def test_get_binding_returns_full_payload(client: TestClient) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    resp = client.get(f"{_BINDINGS_URL}/{binding_id}")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["id"] == binding_id
    assert body["control_id"] == control_id
    assert body["target_type"] == "env"
    assert body["target_id"] == "prod"
    assert body["enabled"] is True
    assert body["namespace_key"] == "default"


def test_get_unknown_binding_returns_404(client: TestClient) -> None:
    resp = client.get(f"{_BINDINGS_URL}/999999")
    assert resp.status_code == 404
    assert resp.json()["error_code"] == "CONTROL_BINDING_NOT_FOUND"


def test_binding_id_routes_authorize_the_stored_target(client: TestClient) -> None:
    # Given a binding whose opaque target is stored only in the database.
    control_id = _create_control(client)
    binding_id = _create_binding(
        client,
        control_id=control_id,
        target_type="custom_target",
        target_id="target-42",
    )["binding_id"]
    calls: list[tuple[str, Operation, dict[str, Any] | None]] = []

    class RecordingAuthorizer:
        binding_target_authorization = True

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request
            calls.append(("identity", operation, None))
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY, is_admin=True)

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request
            calls.append(("authorize", operation, context))
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY, is_admin=True)

    set_authorizer(RecordingAuthorizer())

    # When each by-ID route is called without target data in the request.
    get_resp = client.get(f"{_BINDINGS_URL}/{binding_id}")
    patch_resp = client.patch(f"{_BINDINGS_URL}/{binding_id}", json={"enabled": False})
    delete_resp = client.delete(f"{_BINDINGS_URL}/{binding_id}")

    # Then every authorization call receives the target stored on the binding.
    assert get_resp.status_code == 200, get_resp.text
    assert patch_resp.status_code == 200, patch_resp.text
    assert delete_resp.status_code == 200, delete_resp.text
    target_context = {"target_type": "custom_target", "target_id": "target-42"}
    assert calls == [
        ("identity", Operation.CONTROL_BINDINGS_READ, None),
        ("authorize", Operation.CONTROL_BINDINGS_READ, target_context),
        ("identity", Operation.CONTROL_BINDINGS_WRITE, None),
        ("authorize", Operation.CONTROL_BINDINGS_WRITE, target_context),
        ("identity", Operation.CONTROL_BINDINGS_WRITE, None),
        ("authorize", Operation.CONTROL_BINDINGS_WRITE, target_context),
    ]


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
@pytest.mark.parametrize("exists", [True, False])
@pytest.mark.parametrize(
    ("api_key", "expected_error_code"),
    [(None, "AUTH_MISSING_KEY"), ("wrong-key", "AUTH_INVALID_KEY")],
)
def test_binding_id_routes_preserve_authentication_errors(
    method: str,
    exists: bool,
    api_key: str | None,
    expected_error_code: str,
    client: TestClient,
    app: object,
) -> None:
    # Given: a caller with no valid credential and an existing or missing ID.
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]
    headers = {} if api_key is None else {"X-API-Key": api_key}
    unauthorized_client = TestClient(app, raise_server_exceptions=True, headers=headers)

    # When: the caller accesses the binding by ID.
    url = f"{_BINDINGS_URL}/{binding_id if exists else 999_999}"
    if method == "get":
        response = unauthorized_client.get(url)
    elif method == "patch":
        response = unauthorized_client.patch(url, json={"enabled": False})
    else:
        response = unauthorized_client.delete(url)

    # Then: the route preserves the normal 401 challenge.
    assert response.status_code == 401
    assert response.json()["error_code"] == expected_error_code
    assert response.headers["WWW-Authenticate"] == "ApiKey"


@pytest.mark.parametrize("method", ["patch", "delete"])
def test_binding_id_write_checks_local_access_before_lookup(
    method: str, non_admin_client: TestClient
) -> None:
    # Given: a valid non-admin key and a missing binding ID.
    url = f"{_BINDINGS_URL}/999999"

    # When: the caller attempts an ID-based write.
    if method == "patch":
        response = non_admin_client.patch(url, json={"enabled": False})
    else:
        response = non_admin_client.delete(url)

    # Then: the operation-wide access check preserves the normal 403.
    assert response.status_code == 403


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_binding_id_lookup_is_scoped_before_target_authorization(
    method: str, client: TestClient
) -> None:
    class NamespaceAuthorizer:
        binding_target_authorization = True
        namespace_key = "other-namespace"

        def __init__(self) -> None:
            self.target_calls = 0

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request, operation
            return Principal(namespace_key=self.namespace_key, is_admin=True)

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request, operation, context
            self.target_calls += 1
            return Principal(namespace_key=self.namespace_key, is_admin=True)

    # Given: a binding in another namespace and an identity in the default namespace.
    authorizer = NamespaceAuthorizer()
    set_authorizer(authorizer)
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]
    authorizer.namespace_key = DEFAULT_NAMESPACE_KEY
    authorizer.target_calls = 0

    # When: the caller tries the foreign ID and a missing ID.
    def request_id(requested_id: int) -> Response:
        url = f"{_BINDINGS_URL}/{requested_id}"
        if method == "get":
            return client.get(url)
        if method == "patch":
            return client.patch(url, json={"enabled": False})
        return client.delete(url)

    foreign = request_id(binding_id)
    missing = request_id(999_999)

    # Then: neither ID reaches target authorization or mutates the binding.
    assert foreign.status_code == missing.status_code == 404
    assert foreign.json()["error_code"] == missing.json()["error_code"] == (
        "CONTROL_BINDING_NOT_FOUND"
    )
    assert authorizer.target_calls == 0
    authorizer.namespace_key = "other-namespace"
    stored = client.get(f"{_BINDINGS_URL}/{binding_id}")
    assert stored.status_code == 200
    assert stored.json()["enabled"] is True


def test_binding_id_identity_failure_does_not_depend_on_id(
    client: TestClient,
) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    class UnavailableAuthorizer:
        binding_target_authorization = True

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request, operation
            raise APIError(
                status_code=503,
                error_code=ErrorCode.AUTH_MISCONFIGURED,
                reason=ErrorReason.SERVICE_UNAVAILABLE,
                detail="Authorization service unavailable.",
            )

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            raise AssertionError("Target authorization must not run after identity failure")

    # Given: the identity service is unavailable before any binding lookup.
    set_authorizer(UnavailableAuthorizer())

    # When: the caller requests an existing and a missing ID.
    existing = client.get(f"{_BINDINGS_URL}/{binding_id}")
    missing = client.get(f"{_BINDINGS_URL}/999999")

    # Then: both fail with the same upstream error.
    assert existing.status_code == missing.status_code == 503
    assert existing.json()["error_code"] == missing.json()["error_code"] == "AUTH_MISCONFIGURED"


@pytest.mark.parametrize("denial", ["forbidden", "not_found"])
def test_binding_id_target_denial_looks_like_missing_binding(
    denial: str, client: TestClient
) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    class DenyingAuthorizer:
        binding_target_authorization = True

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request, operation
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY)

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request, operation, context
            if denial == "forbidden":
                raise ForbiddenError(
                    error_code=ErrorCode.AUTH_INSUFFICIENT_PRIVILEGES,
                    detail="Target access denied.",
                )
            raise NotFoundError(
                error_code=ErrorCode.AUTH_INVALID_KEY,
                detail="Target not found.",
                resource="Target",
            )

    # Given: an identity in the binding's namespace without target access.
    set_authorizer(DenyingAuthorizer())

    # When: the caller requests the denied binding and a missing ID.
    denied = client.get(f"{_BINDINGS_URL}/{binding_id}")
    missing = client.get(f"{_BINDINGS_URL}/999999")

    # Then: both use the binding-not-found response contract.
    assert denied.status_code == missing.status_code == 404
    assert denied.json()["error_code"] == missing.json()["error_code"] == (
        "CONTROL_BINDING_NOT_FOUND"
    )


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_binding_id_rejects_namespace_changed_by_target_authorization(
    method: str, client: TestClient
) -> None:
    # Given: identity resolves to the binding namespace, but target auth changes it.
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    class MismatchedNamespaceAuthorizer:
        binding_target_authorization = True
        authorization_namespace = "other-namespace"

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request, operation
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY)

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request, operation, context
            return Principal(namespace_key=self.authorization_namespace)

    authorizer = MismatchedNamespaceAuthorizer()
    set_authorizer(authorizer)

    # When: the caller reads or mutates the binding by ID.
    url = f"{_BINDINGS_URL}/{binding_id}"
    if method == "get":
        response = client.get(url)
    elif method == "patch":
        response = client.patch(url, json={"enabled": False})
    else:
        response = client.delete(url)

    # Then: it looks missing, and PATCH/DELETE leave the row untouched.
    missing = client.get(f"{_BINDINGS_URL}/999999")
    assert response.status_code == missing.status_code == 404
    assert response.json()["error_code"] == missing.json()["error_code"] == (
        "CONTROL_BINDING_NOT_FOUND"
    )

    authorizer.authorization_namespace = DEFAULT_NAMESPACE_KEY
    stored = client.get(url)
    assert stored.status_code == 200, stored.text
    assert stored.json()["enabled"] is True


def test_binding_id_legacy_authorizer_preserves_namespace_wide_check(client: TestClient) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]
    contexts: list[dict[str, Any] | None] = []

    class LegacyAuthorizer:
        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request, operation
            contexts.append(context)
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY)

    # Given: a provider that implements the original authorize-only contract.
    set_authorizer(LegacyAuthorizer())

    # When: an ID-based binding read succeeds.
    response = client.get(f"{_BINDINGS_URL}/{binding_id}")

    # Then: the legacy provider receives the same single targetless check as before.
    assert response.status_code == 200
    assert contexts == [None]


@pytest.mark.parametrize(
    ("method", "operation"),
    [
        ("get", Operation.CONTROL_BINDINGS_READ),
        ("patch", Operation.CONTROL_BINDINGS_WRITE),
        ("delete", Operation.CONTROL_BINDINGS_WRITE),
    ],
)
@pytest.mark.parametrize(
    ("namespace_key", "expected_status"),
    [(DEFAULT_NAMESPACE_KEY, 200), ("other-namespace", 404)],
)
def test_binding_id_non_orbit_http_upstream_preserves_targetless_check(
    method: str,
    operation: Operation,
    namespace_key: str,
    expected_status: int,
    client: TestClient,
) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]
    upstream_requests: list[httpx.Request] = []

    def upstream_auth(request: httpx.Request) -> Response:
        upstream_requests.append(request)
        if "context" in json.loads(request.content):
            # This upstream accepted the old namespace-wide contract only.
            return Response(400, json={"detail": "Unexpected target context"})
        return Response(200, json={"namespace_key": namespace_key})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    set_authorizer(
        HttpUpstreamAuthProvider(
            HttpUpstreamConfig(url="https://custom.example/check"),
            client=upstream_client,
        )
    )

    url = f"{_BINDINGS_URL}/{binding_id}"
    if method == "get":
        response = client.get(url)
    elif method == "patch":
        response = client.patch(url, json={"enabled": False})
    else:
        response = client.delete(url)

    assert response.status_code == expected_status, response.text
    assert len(upstream_requests) == 1
    assert str(upstream_requests[0].url) == "https://custom.example/check"
    assert upstream_requests[0].method == "POST"
    assert upstream_requests[0].headers["x-api-key"] == client.headers["x-api-key"]
    assert json.loads(upstream_requests[0].content) == {"operation": operation.value}
    if expected_status == 404:
        assert response.json()["error_code"] == "CONTROL_BINDING_NOT_FOUND"
    elif method == "get":
        assert response.json()["namespace_key"] == DEFAULT_NAMESPACE_KEY
    else:
        assert response.json()["success"] is True

    set_authorizer(HeaderAuthProvider())
    stored = client.get(url)
    if method == "delete" and expected_status == 200:
        assert stored.status_code == 404
    else:
        assert stored.status_code == 200
        assert stored.json()["enabled"] is (method != "patch" or expected_status != 200)


@pytest.mark.parametrize(
    ("method", "operation"),
    [("GET", Operation.CONTROL_BINDINGS_READ), ("DELETE", Operation.CONTROL_BINDINGS_WRITE)],
)
def test_binding_id_orbit_http_upstream_authorizes_stored_target(
    client: TestClient, method: str, operation: Operation
) -> None:
    # Given: Orbit requires target context for management authorization.
    control_id = _create_control(client)
    target_id = str(uuid.uuid4())
    binding_id = _create_binding(
        client, control_id=control_id, target_type="log_stream", target_id=target_id
    )["binding_id"]
    upstream_requests: list[httpx.Request] = []

    def upstream_auth(request: httpx.Request) -> Response:
        upstream_requests.append(request)
        if request.url.path == "/internal/auth/resolve_tenant_context":
            return Response(200, json={"namespace_key": DEFAULT_NAMESPACE_KEY})
        body = json.loads(request.content)
        if body.get("context") != {"target_type": "log_stream", "target_id": target_id}:
            return Response(400, json={"detail": "Target context required"})
        return Response(200, json={"namespace_key": DEFAULT_NAMESPACE_KEY})

    upstream_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream_auth))
    set_authorizer(
        HttpUpstreamAuthProvider(
            HttpUpstreamConfig(
                url="https://orbit.example/internal/auth/agent_control/check_management_access",
                identity_url="https://orbit.example/internal/auth/resolve_tenant_context",
                binding_list_requires_target=True,
            ),
            client=upstream_client,
        )
    )

    # When: an ID-based read or delete has no target parameters in the request.
    response = client.request(method, f"{_BINDINGS_URL}/{binding_id}")

    # Then: identity resolution precedes a target-bound management check.
    assert response.status_code == 200, response.text
    assert [request.url.path for request in upstream_requests] == [
        "/internal/auth/resolve_tenant_context",
        "/internal/auth/agent_control/check_management_access",
    ]
    assert json.loads(upstream_requests[1].content) == {
        "operation": operation.value,
        "context": {"target_type": "log_stream", "target_id": target_id},
    }


def test_binding_id_delete_rechecks_the_authorized_namespace(
    client: TestClient,
) -> None:
    # Given a binding in the default namespace and an authorizer resolving another one.
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]
    authorized_namespace = "other-namespace"

    class NamespaceAuthorizer:
        binding_target_authorization = True

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request, operation
            return Principal(namespace_key=authorized_namespace, is_admin=True)

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request, operation, context
            return Principal(namespace_key=authorized_namespace, is_admin=True)

    set_authorizer(NamespaceAuthorizer())

    # When deletion is authorized for a namespace that does not own the row.
    delete_resp = client.delete(f"{_BINDINGS_URL}/{binding_id}")

    # Then the scoped mutation is rejected and the original binding remains.
    assert delete_resp.status_code == 404
    authorized_namespace = DEFAULT_NAMESPACE_KEY
    get_resp = client.get(f"{_BINDINGS_URL}/{binding_id}")
    assert get_resp.status_code == 200, get_resp.text


def test_binding_id_patch_rechecks_the_authorized_namespace(
    client: TestClient,
) -> None:
    # Given a binding in the default namespace and an authorizer resolving another one.
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]
    authorized_namespace = "other-namespace"

    class NamespaceAuthorizer:
        binding_target_authorization = True

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request, operation
            return Principal(namespace_key=authorized_namespace, is_admin=True)

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request, operation, context
            return Principal(namespace_key=authorized_namespace, is_admin=True)

    set_authorizer(NamespaceAuthorizer())

    # When an update is authorized for a namespace that does not own the row.
    patch_resp = client.patch(
        f"{_BINDINGS_URL}/{binding_id}",
        json={"enabled": False},
    )

    # Then the scoped mutation is rejected and the original binding remains enabled.
    assert patch_resp.status_code == 404
    authorized_namespace = DEFAULT_NAMESPACE_KEY
    get_resp = client.get(f"{_BINDINGS_URL}/{binding_id}")
    assert get_resp.status_code == 200, get_resp.text
    assert get_resp.json()["enabled"] is True


def test_binding_id_path_validation_runs_before_authorization(
    client: TestClient,
) -> None:
    # Given an authorizer that records every invocation.
    calls: list[Operation] = []

    class RecordingAuthorizer:
        binding_target_authorization = True

        async def resolve_identity(self, request: Any, operation: Operation) -> Principal:
            del request
            calls.append(operation)
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY, is_admin=True)

        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request, context
            calls.append(operation)
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY, is_admin=True)

    set_authorizer(RecordingAuthorizer())

    # When a caller supplies a non-integer binding ID.
    resp = client.get(f"{_BINDINGS_URL}/not-an-integer")

    # Then FastAPI reports validation without loading or authorizing a binding.
    assert resp.status_code == 422
    assert calls == []


def test_list_bindings_returns_all(client: TestClient) -> None:
    control_id = _create_control(client)
    _create_binding(
        client, control_id=control_id, target_type="env", target_id="prod"
    )
    _create_binding(
        client, control_id=control_id, target_type="env", target_id="dev"
    )

    resp = client.get(_BINDINGS_URL)
    assert resp.status_code == 200, resp.text
    bindings = resp.json()["bindings"]
    assert {b["target_id"] for b in bindings if b["control_id"] == control_id} == {
        "prod",
        "dev",
    }


def test_list_bindings_returns_pagination_metadata(client: TestClient) -> None:
    control_id = _create_control(client)
    _create_binding(client, control_id=control_id, target_id="prod")
    _create_binding(client, control_id=control_id, target_id="dev")

    resp = client.get(_BINDINGS_URL, params={"limit": 1})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert len(body["bindings"]) == 1
    assert body["pagination"]["has_more"] is True
    assert body["pagination"]["next_cursor"] is not None
    assert body["pagination"]["limit"] == 1
    assert body["pagination"]["total"] == 2


def test_list_bindings_cursor_walks_pages(client: TestClient) -> None:
    control_id = _create_control(client)
    first_id = _create_binding(client, control_id=control_id, target_id="prod")[
        "binding_id"
    ]
    second_id = _create_binding(client, control_id=control_id, target_id="dev")[
        "binding_id"
    ]

    page_one = client.get(_BINDINGS_URL, params={"limit": 1}).json()
    cursor = page_one["pagination"]["next_cursor"]
    assert cursor is not None

    page_two = client.get(
        _BINDINGS_URL, params={"limit": 1, "cursor": cursor}
    ).json()

    page_one_ids = [b["id"] for b in page_one["bindings"]]
    page_two_ids = [b["id"] for b in page_two["bindings"]]
    # Cursor walks newest-first; the first page returns the most recent
    # binding, the second page returns the older one.
    assert {*page_one_ids, *page_two_ids} == {first_id, second_id}
    assert page_two["pagination"]["has_more"] is False


def test_list_bindings_with_target_filter(client: TestClient) -> None:
    control_id = _create_control(client)
    _create_binding(
        client, control_id=control_id, target_type="env", target_id="prod"
    )
    _create_binding(
        client, control_id=control_id, target_type="env", target_id="dev"
    )

    resp = client.get(
        _BINDINGS_URL, params={"target_type": "env", "target_id": "prod"}
    )
    assert resp.status_code == 200, resp.text
    target_ids = [b["target_id"] for b in resp.json()["bindings"]]
    assert target_ids == ["prod"]


def test_patch_binding_toggles_enabled(client: TestClient) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    resp = client.patch(
        f"{_BINDINGS_URL}/{binding_id}", json={"enabled": False}
    )
    assert resp.status_code == 200, resp.text
    assert resp.json() == {"success": True, "enabled": False}

    fetched = client.get(f"{_BINDINGS_URL}/{binding_id}").json()
    assert fetched["enabled"] is False


def test_patch_binding_updates_updated_at(client: TestClient) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    initial = client.get(f"{_BINDINGS_URL}/{binding_id}").json()
    initial_updated_at = initial["updated_at"]

    resp = client.patch(
        f"{_BINDINGS_URL}/{binding_id}", json={"enabled": False}
    )
    assert resp.status_code == 200, resp.text

    after_patch = client.get(f"{_BINDINGS_URL}/{binding_id}").json()
    assert after_patch["updated_at"] != initial_updated_at


def test_patch_unknown_binding_returns_404(client: TestClient) -> None:
    resp = client.patch(
        f"{_BINDINGS_URL}/999999", json={"enabled": False}
    )
    assert resp.status_code == 404


def test_delete_binding_removes_it(client: TestClient) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    resp = client.delete(f"{_BINDINGS_URL}/{binding_id}")
    assert resp.status_code == 200, resp.text
    assert resp.json() == {"success": True}

    follow_up = client.get(f"{_BINDINGS_URL}/{binding_id}")
    assert follow_up.status_code == 404


def test_delete_unknown_binding_returns_404(client: TestClient) -> None:
    resp = client.delete(f"{_BINDINGS_URL}/999999")
    assert resp.status_code == 404


def test_non_admin_cannot_write(non_admin_client: TestClient, client: TestClient) -> None:
    control_id = _create_control(client)

    create_resp = non_admin_client.put(
        _BINDINGS_URL,
        json={
            "target_type": "env",
            "target_id": "prod",
            "control_id": control_id,
        },
    )
    assert create_resp.status_code == 403

    binding_id = _create_binding(client, control_id=control_id)["binding_id"]

    patch_resp = non_admin_client.patch(
        f"{_BINDINGS_URL}/{binding_id}", json={"enabled": False}
    )
    assert patch_resp.status_code == 403

    delete_resp = non_admin_client.delete(f"{_BINDINGS_URL}/{binding_id}")
    assert delete_resp.status_code == 403

    unchanged = client.get(f"{_BINDINGS_URL}/{binding_id}")
    assert unchanged.status_code == 200, unchanged.text
    assert unchanged.json()["enabled"] is True


def test_non_admin_can_read(non_admin_client: TestClient, client: TestClient) -> None:
    control_id = _create_control(client)
    _create_binding(client, control_id=control_id)

    resp = non_admin_client.get(_BINDINGS_URL)
    assert resp.status_code == 200, resp.text


# Natural-key (idempotent) endpoints.


def test_binding_writes_reject_disabling_with_rollout_enabled(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_RESTRICT_ORG_CONTROL_WRITES", "enabled")
    control_id = _create_control(client)
    key = {"target_type": "env", "target_id": "prod", "control_id": control_id}
    by_key = f"{_BINDINGS_URL}/by-key"
    response = client.put(by_key, json={**key, "step_names": ["book"]})
    assert response.status_code == 200, response.text
    binding_url = f"{_BINDINGS_URL}/{response.json()['binding_id']}"
    new_target = {"target_type": "env", "target_id": "other", "enabled": False}

    for method, url, body in (
        ("PUT", _BINDINGS_URL, {**new_target, "control_id": control_id}),
        ("PUT", by_key, {**key, "enabled": False}),
        ("PATCH", by_key, {**key, "enabled": False, "step_names": ["other"]}),
        ("PATCH", binding_url, {"enabled": False}),
        (
            "POST",
            f"/api/v1/controls/{control_id}/clone-and-bind",
            {"target_binding": new_target},
        ),
    ):
        response = client.request(method, url, json=body)
        assert response.status_code == 400, response.text
        assert "by-key:delete" in response.json()["hint"]

    response = client.get(binding_url)
    assert response.status_code == 200, response.text
    assert response.json()["enabled"] is True
    assert response.json()["step_names"] == ["book"]
    response = client.get(_BINDINGS_URL, params={"target_type": "env", "target_id": "other"})
    assert response.status_code == 200, response.text
    assert response.json()["bindings"] == []


def test_upsert_by_key_creates_new_binding(client: TestClient) -> None:
    control_id = _create_control(client)
    body = {
        "target_type": "env",
        "target_id": "prod",
        "control_id": control_id,
        "enabled": True,
    }
    resp = client.put(f"{_BINDINGS_URL}/by-key", json=body)
    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["created"] is True
    assert payload["enabled"] is True
    assert isinstance(payload["binding_id"], int)


def test_upsert_by_key_is_idempotent_and_updates_enabled(
    client: TestClient,
) -> None:
    control_id = _create_control(client)
    body = {
        "target_type": "env",
        "target_id": "prod",
        "control_id": control_id,
        "enabled": True,
    }
    first = client.put(f"{_BINDINGS_URL}/by-key", json=body).json()
    second = client.put(
        f"{_BINDINGS_URL}/by-key", json={**body, "enabled": False}
    ).json()

    assert second["created"] is False
    assert second["enabled"] is False
    assert second["binding_id"] == first["binding_id"]


def test_upsert_by_key_updates_updated_at_on_existing_row(
    client: TestClient,
) -> None:
    control_id = _create_control(client)
    body = {
        "target_type": "env",
        "target_id": "prod",
        "control_id": control_id,
        "enabled": True,
    }
    first_id = client.put(f"{_BINDINGS_URL}/by-key", json=body).json()["binding_id"]
    initial = client.get(f"{_BINDINGS_URL}/{first_id}").json()
    initial_updated_at = initial["updated_at"]

    client.put(f"{_BINDINGS_URL}/by-key", json={**body, "enabled": False}).json()
    after_upsert = client.get(f"{_BINDINGS_URL}/{first_id}").json()
    assert after_upsert["updated_at"] != initial_updated_at


def test_patch_by_key_updates_existing_binding(client: TestClient) -> None:
    control_id = _create_control(client)
    binding_id = _create_binding(client, control_id=control_id)["binding_id"]
    body = {
        "target_type": "env",
        "target_id": "prod",
        "control_id": control_id,
        "enabled": False,
    }

    resp = client.patch(f"{_BINDINGS_URL}/by-key", json=body)

    assert resp.status_code == 200, resp.text
    assert resp.json() == {"success": True, "enabled": False}
    fetched = client.get(f"{_BINDINGS_URL}/{binding_id}").json()
    assert fetched["enabled"] is False


def test_patch_by_key_returns_404_without_creating_binding(client: TestClient) -> None:
    control_id = _create_control(client)
    body = {
        "target_type": "env",
        "target_id": "prod",
        "control_id": control_id,
        "enabled": False,
    }

    resp = client.patch(f"{_BINDINGS_URL}/by-key", json=body)

    assert resp.status_code == 404
    assert resp.json()["error_code"] == "CONTROL_BINDING_NOT_FOUND"
    bindings = client.get(
        _BINDINGS_URL,
        params={"target_type": "env", "target_id": "prod", "control_id": control_id},
    ).json()["bindings"]
    assert bindings == []


def test_patch_by_key_passes_target_context_to_authorizer(
    client: TestClient,
) -> None:
    control_id = _create_control(client)
    _create_binding(client, control_id=control_id)
    calls: list[tuple[Operation, dict[str, Any] | None]] = []

    class RecordingAuthorizer:
        async def authorize(
            self,
            request: Any,
            operation: Operation,
            context: dict[str, Any] | None = None,
        ) -> Principal:
            del request
            calls.append((operation, context))
            return Principal(namespace_key=DEFAULT_NAMESPACE_KEY, is_admin=True)

    set_authorizer(RecordingAuthorizer())

    resp = client.patch(
        f"{_BINDINGS_URL}/by-key",
        json={
            "target_type": "env",
            "target_id": "prod",
            "control_id": control_id,
            "enabled": False,
        },
    )

    assert resp.status_code == 200, resp.text
    assert calls == [
        (
            Operation.CONTROL_BINDINGS_WRITE,
            {"target_type": "env", "target_id": "prod"},
        )
    ]


def test_delete_by_key_removes_existing_binding(client: TestClient) -> None:
    control_id = _create_control(client)
    client.put(
        f"{_BINDINGS_URL}/by-key",
        json={
            "target_type": "env",
            "target_id": "prod",
            "control_id": control_id,
        },
    )
    resp = client.post(
        f"{_BINDINGS_URL}/by-key:delete",
        json={
            "target_type": "env",
            "target_id": "prod",
            "control_id": control_id,
        },
    )
    assert resp.status_code == 200
    assert resp.json() == {"deleted": True}


def test_delete_by_key_is_idempotent_when_missing(client: TestClient) -> None:
    control_id = _create_control(client)
    resp = client.post(
        f"{_BINDINGS_URL}/by-key:delete",
        json={
            "target_type": "env",
            "target_id": "prod",
            "control_id": control_id,
        },
    )
    assert resp.status_code == 200
    assert resp.json() == {"deleted": False}


def test_non_admin_cannot_use_by_key_endpoints(
    non_admin_client: TestClient, client: TestClient
) -> None:
    control_id = _create_control(client)
    body = {
        "target_type": "env",
        "target_id": "prod",
        "control_id": control_id,
    }
    upsert_resp = non_admin_client.put(f"{_BINDINGS_URL}/by-key", json=body)
    assert upsert_resp.status_code == 403

    patch_resp = non_admin_client.patch(
        f"{_BINDINGS_URL}/by-key", json={**body, "enabled": False}
    )
    assert patch_resp.status_code == 403

    delete_resp = non_admin_client.post(
        f"{_BINDINGS_URL}/by-key:delete", json=body
    )
    assert delete_resp.status_code == 403
