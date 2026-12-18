from agent_control_evaluators import EvaluatorConfig
from agent_control_models.cisco_ai_defense import CiscoAIDefenseConfig as SharedCiscoAIDefenseConfig


class CiscoAIDefenseConfig(EvaluatorConfig, SharedCiscoAIDefenseConfig):
    """Configuration for the optional Cisco AI Defense evaluator."""
