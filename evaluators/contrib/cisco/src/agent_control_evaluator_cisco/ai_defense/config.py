"""Configuration and runtime endpoint policy for Cisco AI Defense."""

from __future__ import annotations

from types import MappingProxyType
from typing import Any, Literal

from agent_control_evaluators import EvaluatorConfig
from pydantic import Field, field_validator

AI_DEFENSE_API_KEY_ENV = "AI_DEFENSE_API_KEY"

REGION_BASE_URLS = MappingProxyType(
    {
        "us": "https://us.api.inspect.aidefense.security.cisco.com",
        "ap": "https://ap.api.inspect.aidefense.security.cisco.com",
        "eu": "https://eu.api.inspect.aidefense.security.cisco.com",
    }
)


def build_endpoint(base_url: str) -> str:
    """Build the Chat Inspection path for a regional Cisco service root."""
    return f"{base_url.rstrip('/')}/api/v1/inspect/chat"


_CHAT_INSPECTION_ENDPOINTS = frozenset(build_endpoint(url) for url in REGION_BASE_URLS.values())


class CiscoAIDefenseConfig(EvaluatorConfig):
    """Cisco AI Defense settings.

    Endpoint policy is checked through :attr:`endpoint_url` when an applicable
    Cisco control is evaluated. The generic control parser may validate this
    model while loading controls outside the evaluator's scope, so the URL
    field intentionally remains a plain string here.
    """

    region: Literal["us", "ap", "eu"] | None = "us"
    api_url: str | None = None
    timeout_ms: int = Field(default=15_000, ge=1)
    on_error: Literal["allow", "deny"] = "allow"
    payload_field: Literal["input", "output"] | None = None
    messages_strategy: Literal["single", "history"] = "history"
    metadata: dict[str, Any] | None = None
    inspect_config: dict[str, Any] | None = None
    include_raw_response: bool = False

    @field_validator("api_url", mode="before")
    @classmethod
    def blank_api_url_uses_region(cls, value: object) -> object:
        """Treat blank endpoint overrides as unset for legacy compatibility."""
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @property
    def endpoint_url(self) -> str:
        """Resolve the regional endpoint or validate an exact approved override.

        Raises:
            ValueError: If the configured endpoint is not an official regional
                Cisco AI Defense Chat Inspection endpoint.
        """
        if self.api_url is not None:
            if self.api_url not in _CHAT_INSPECTION_ENDPOINTS:
                raise ValueError("Use a supported regional Cisco AI Defense Chat Inspection URL.")
            return self.api_url
        return build_endpoint(REGION_BASE_URLS[self.region or "us"])
