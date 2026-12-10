"""Authoring may defer version resolution, but structured execution needs a pin."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import httpx
import pytest
from agent_control_evaluator_galileo.decision_models import (
    DecisionModelsEvaluator,
    DecisionModelsEvaluatorConfig,
)
from agent_control_evaluator_galileo.llm import LlmEvaluator, LlmEvaluatorConfig
from agent_control_evaluator_galileo.luna import LunaEvaluator, LunaEvaluatorConfig
from agent_control_models import JSONObject, Step
from pydantic import ValidationError

GalileoConfigClass = (
    type[LunaEvaluatorConfig] | type[LlmEvaluatorConfig] | type[DecisionModelsEvaluatorConfig]
)
GalileoEvaluatorClass = type[LunaEvaluator] | type[LlmEvaluator] | type[DecisionModelsEvaluator]

CONFIG_CLASSES = [LunaEvaluatorConfig, LlmEvaluatorConfig, DecisionModelsEvaluatorConfig]
EVALUATOR_CLASSES = [LunaEvaluator, LlmEvaluator, DecisionModelsEvaluator]


@pytest.mark.parametrize("config_class", CONFIG_CLASSES, ids=["luna", "llm", "decision_models"])
@pytest.mark.parametrize(
    "version_fields", [{}, {"scorer_version_id": None}], ids=["omitted", "null"]
)
def test_config_accepts_unresolved_version(
    config_class: GalileoConfigClass, version_fields: JSONObject
) -> None:
    # Given: a control being authored before the caller resolves its version
    config = {"scorer_id": "scorer-123", **version_fields}
    # When: validating the evaluator configuration
    parsed = config_class.model_validate(config)
    # Then: the version remains unresolved instead of choosing a default
    assert parsed.scorer_version_id is None
    assert parsed.model_dump(mode="json")["scorer_version_id"] is None


@pytest.mark.parametrize("config_class", CONFIG_CLASSES, ids=["luna", "llm", "decision_models"])
def test_config_rejects_empty_supplied_version(config_class: GalileoConfigClass) -> None:
    # Given: a supplied version that is empty rather than unresolved
    config = {"scorer_id": "scorer-123", "scorer_version_id": ""}
    # When/Then: the existing non-empty constraint rejects it
    with pytest.raises(ValidationError, match="scorer_version_id"):
        config_class.model_validate(config)


@pytest.mark.parametrize("config_class", CONFIG_CLASSES, ids=["luna", "llm", "decision_models"])
def test_config_preserves_supplied_version(config_class: GalileoConfigClass) -> None:
    # Given: a version resolved by the caller
    config = {"scorer_id": "scorer-123", "scorer_version_id": "version-123"}
    # When: validating the control configuration
    parsed = config_class.model_validate(config)
    # Then: the execution pin is preserved
    assert parsed.scorer_version_id == "version-123"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "evaluator_class", EVALUATOR_CLASSES, ids=["luna", "llm", "decision_models"]
)
@pytest.mark.parametrize(
    "version_fields", [{}, {"scorer_version_id": None}], ids=["omitted", "null"]
)
async def test_evaluation_rejects_unresolved_version_before_http(
    monkeypatch: pytest.MonkeyPatch,
    evaluator_class: GalileoEvaluatorClass,
    version_fields: JSONObject,
) -> None:
    # Given: an authored control with valid runtime context but no resolved version
    monkeypatch.setenv("GALILEO_API_SECRET_KEY", "test-secret")
    monkeypatch.setenv("GALILEO_LUNA_INVOKE_URL", "http://runners:8090")
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_LLM_EVALUATOR", "enabled")
    monkeypatch.setenv("GALILEO_FEATURE_FLAG_DECISION_MODELS_EVALUATOR", "enabled")
    evaluator = evaluator_class.from_dict({"scorer_id": "scorer-123", **version_fields})
    step = Step(type="llm", name="answer", input="question", output="answer")
    extensions: JSONObject = {"namespace_key": "org-1", "caller_id": "user-1"}
    post = AsyncMock(side_effect=AssertionError("Unresolved versions must never reach HTTP"))

    # When: invoking the public evaluator hook with authenticated runtime extensions
    try:
        with patch.object(httpx.AsyncClient, "post", post):
            result = await evaluator.evaluate_with_extensions("question", step, extensions)
    finally:
        await evaluator.aclose()

    # Then: evaluation returns an explicit local validation error without HTTP
    assert result.matched is False
    assert "requires a scorer_version_id" in (result.error or "")
    assert result.metadata["error_type"] == "ValueError"
    post.assert_not_awaited()
