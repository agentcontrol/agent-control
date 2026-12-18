"""Cisco AI Defense config shared by control validation and the optional evaluator."""

from types import MappingProxyType
from typing import Any, Literal

from pydantic import ConfigDict, Field, ValidationError, field_validator

from .base import BaseModel

CISCO_AI_DEFENSE_EVALUATOR = "cisco.ai_defense"
CISCO_AI_DEFENSE_API_KEY_ENV = "AI_DEFENSE_API_KEY"

# Regional servers from the Cisco AI Defense Chat Inspection API reference.
REGION_BASE_URLS = MappingProxyType(
    {
        "us": "https://us.api.inspect.aidefense.security.cisco.com",
        "ap": "https://ap.api.inspect.aidefense.security.cisco.com",
        "eu": "https://eu.api.inspect.aidefense.security.cisco.com",
    }
)


def build_endpoint(base_url: str) -> str:
    return f"{base_url.rstrip('/')}/api/v1/inspect/chat"


_CHAT_INSPECTION_ENDPOINTS = frozenset(build_endpoint(url) for url in REGION_BASE_URLS.values())


class CiscoAIDefenseConfig(BaseModel):
    """Control-authored settings for Cisco AI Defense Chat Inspection."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    region: Literal["us", "ap", "eu"] | None = "us"
    api_url: str | None = Field(
        default=None, description="Override with an official regional Chat Inspection URL."
    )
    timeout_ms: int = Field(default=15_000, ge=1)
    on_error: Literal["allow", "deny"] = "allow"
    payload_field: Literal["input", "output"] | None = None
    messages_strategy: Literal["single", "history"] = "history"
    metadata: dict[str, Any] | None = None
    inspect_config: dict[str, Any] | None = None
    include_raw_response: bool = False

    @field_validator("api_url")
    @classmethod
    def validate_api_url(cls, api_url: str | None) -> str | None:
        # An exact endpoint match also excludes userinfo, ports, and unrelated paths.
        if api_url is not None and api_url not in _CHAT_INSPECTION_ENDPOINTS:
            raise ValueError("Use an official Cisco AI Defense regional Chat Inspection URL.")
        return api_url

    @property
    def endpoint_url(self) -> str:
        return self.api_url or build_endpoint(REGION_BASE_URLS[self.region or "us"])


def validate_runtime_config(config: dict[str, Any]) -> dict[str, Any]:
    """Validate a stored config, tolerating its former fixed credential setting."""
    if config.get("api_key_env") == CISCO_AI_DEFENSE_API_KEY_ENV:
        config = {name: value for name, value in config.items() if name != "api_key_env"}
    try:
        CiscoAIDefenseConfig.model_validate(config)
    except ValidationError:
        raise ValueError("Invalid Cisco AI Defense control configuration.") from None
    return config
