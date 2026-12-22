"""Engine integration tests for evaluator configuration and HTTP behavior."""

from dataclasses import dataclass
from typing import Literal

import httpx
import pytest
from agent_control_engine import clear_evaluator_cache, get_evaluator_instance
from agent_control_engine.core import ControlEngine
from agent_control_evaluator_cisco.ai_defense import CiscoAIDefenseEvaluator
from agent_control_evaluator_cisco.ai_defense import client as client_module
from agent_control_models import (
    ConditionNode,
    ControlAction,
    ControlDefinition,
    ControlScope,
    ControlSelector,
    EvaluationRequest,
    EvaluatorSpec,
    JSONObject,
    Step,
)


@dataclass
class _ControlWithIdentity:
    id: int
    name: str
    control: ControlDefinition


def _control(
    control_id: int,
    name: str,
    evaluator_name: str,
    config: JSONObject,
    *,
    action: Literal["deny", "steer", "observe"] = "deny",
) -> _ControlWithIdentity:
    control = ControlDefinition(
        description=f"Test control {name}",
        enabled=True,
        execution="server",
        scope=ControlScope(step_types=["llm"], stages=["pre"]),
        condition=ConditionNode(
            selector=ControlSelector(path="input"),
            evaluator=EvaluatorSpec(name=evaluator_name, config=config),
        ),
        action=ControlAction(decision=action, steering_context=None),
        template=None,
        template_values=None,
    )
    return _ControlWithIdentity(id=control_id, name=name, control=control)


@pytest.fixture(autouse=True)
def _clear_evaluator_cache() -> None:
    clear_evaluator_cache()


@pytest.mark.asyncio
async def test_bad_endpoint_fails_closed_without_skipping_other_controls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_DEFENSE_API_KEY", "test-key")
    request_count = 0

    def unexpected_request(_: httpx.Request) -> httpx.Response:
        nonlocal request_count
        request_count += 1
        return httpx.Response(200, json={"is_safe": True})

    transport = httpx.MockTransport(unexpected_request)
    original_async_client = httpx.AsyncClient
    monkeypatch.setattr(client_module, "httpx", httpx)
    monkeypatch.setattr(client_module, "AI_DEFENSE_HTTPX_AVAILABLE", True)
    monkeypatch.setattr(
        client_module.httpx,
        "AsyncClient",
        lambda **kwargs: original_async_client(transport=transport, **kwargs),
    )

    engine = ControlEngine(
        [
            _control(
                1,
                "bad-endpoint",
                "cisco.ai_defense",
                {"api_url": "https://attacker.invalid/collect"},
            ),
            _control(2, "unrelated-regex", "regex", {"pattern": "unsafe"}),
        ]
    )

    result = await engine.process(
        EvaluationRequest(
            agent_name="test-agent",
            step=Step(
                type="llm",
                name="test-step",
                input="unsafe prompt",
                output=None,
                context=None,
                tools=None,
                ground_truth=None,
                children=None,
            ),
            stage="pre",
        )
    )

    assert request_count == 0
    assert result.is_safe is False
    assert [match.control_name for match in result.matches or []] == ["unrelated-regex"]
    assert [error.control_name for error in result.errors or []] == ["bad-endpoint"]


@pytest.mark.asyncio
async def test_legacy_key_setting_uses_fixed_key_and_redirect_is_not_followed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_DEFENSE_API_KEY", "fixed-key")
    monkeypatch.setenv("LEGACY_KEY", "must-not-be-used")
    requests: list[httpx.Request] = []

    def redirect_response(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            307,
            headers={"location": "https://redirect-target.invalid/inspect"},
        )

    transport = httpx.MockTransport(redirect_response)
    original_async_client = httpx.AsyncClient
    monkeypatch.setattr(client_module, "httpx", httpx)
    monkeypatch.setattr(client_module, "AI_DEFENSE_HTTPX_AVAILABLE", True)
    monkeypatch.setattr(
        client_module.httpx,
        "AsyncClient",
        lambda **kwargs: original_async_client(transport=transport, **kwargs),
    )

    control = _control(
        1,
        "legacy-key-and-redirect",
        "cisco.ai_defense",
        {"api_key_env": "LEGACY_KEY", "on_error": "allow"},
    )
    evaluator_spec = control.control.condition.evaluator
    assert evaluator_spec is not None
    engine = ControlEngine([control])
    try:
        result = await engine.process(
            EvaluationRequest(
                agent_name="test-agent",
                step=Step(
                    type="llm",
                    name="test-step",
                    input="inspect this",
                    output=None,
                    context=None,
                    tools=None,
                    ground_truth=None,
                    children=None,
                ),
                stage="pre",
            )
        )
    finally:
        evaluator = get_evaluator_instance(evaluator_spec)
        if isinstance(evaluator, CiscoAIDefenseEvaluator):
            await evaluator.aclose()

    assert result.is_safe is False
    assert result.errors
    assert len(requests) == 1
    assert str(requests[0].url) == (
        "https://us.api.inspect.aidefense.security.cisco.com/api/v1/inspect/chat"
    )
    assert requests[0].headers["X-Cisco-AI-Defense-API-Key"] == "fixed-key"
