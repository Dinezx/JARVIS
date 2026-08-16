from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, model_validator


class AppMode(str, Enum):
    text = "text"
    ui = "ui"
    api = "api"


class ProviderConfig(BaseModel):
    name: str = "openai"
    model: str = "gpt-5.4-mini"
    api_key_env: str = "OPENAI_API_KEY"
    base_url: str | None = None
    timeout_seconds: int = 60

    @model_validator(mode="after")
    def apply_provider_defaults(self) -> "ProviderConfig":
        normalized = self.name.strip().lower()
        defaults = {
            "openai": {"model": "gpt-5.4-mini", "api_key_env": "OPENAI_API_KEY"},
            "gpt": {"model": "gpt-5.4-mini", "api_key_env": "OPENAI_API_KEY"},
            "chatgpt": {"model": "gpt-5.4-mini", "api_key_env": "OPENAI_API_KEY"},
            "anthropic": {"model": "claude-3-5-sonnet-latest", "api_key_env": "ANTHROPIC_API_KEY"},
            "claude": {"model": "claude-3-5-sonnet-latest", "api_key_env": "ANTHROPIC_API_KEY"},
            "gemini": {"model": "gemini-2.0-flash", "api_key_env": "GOOGLE_API_KEY"},
            "google": {"model": "gemini-2.0-flash", "api_key_env": "GOOGLE_API_KEY"},
            "google-gemini": {"model": "gemini-2.0-flash", "api_key_env": "GOOGLE_API_KEY"},
            "ollama": {"model": "llama3.1", "api_key_env": "", "base_url": "http://localhost:11434"},
            "local-llm": {"model": "llama3.1", "api_key_env": "", "base_url": "http://localhost:11434"},
        }

        provider_defaults = defaults.get(normalized)
        if provider_defaults is None:
            return self

        if self.model == ProviderConfig.model_fields["model"].default and "model" in provider_defaults:
            self.model = provider_defaults["model"]
        if self.api_key_env == ProviderConfig.model_fields["api_key_env"].default and "api_key_env" in provider_defaults:
            self.api_key_env = provider_defaults["api_key_env"]
        if self.base_url is None and "base_url" in provider_defaults:
            self.base_url = provider_defaults["base_url"]
        return self


class LoggingConfig(BaseModel):
    level: str = "INFO"
    structured: bool = True


class MemoryConfig(BaseModel):
    sqlite_path: str = "data/jarvis.db"
    chroma_path: str = "data/chroma"
    enabled: bool = True


class AppConfig(BaseModel):
    mode: AppMode = AppMode.text
    theme: str = "futuristic"
    confirm_dangerous_actions: bool = True


class Settings(BaseModel):
    app: AppConfig = Field(default_factory=AppConfig)
    provider: ProviderConfig = Field(default_factory=ProviderConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)


class UserRequest(BaseModel):
    text: str
    source: str = "text"
    metadata: dict[str, Any] = Field(default_factory=dict)


class TaskStep(BaseModel):
    id: str
    action: str
    target: str | None = None
    args: dict[str, Any] = Field(default_factory=dict)
    requires_confirmation: bool = False


class TaskPlan(BaseModel):
    request: str
    intent: str
    steps: list[TaskStep] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)


class ExecutionResult(BaseModel):
    success: bool
    message: str
    data: dict[str, Any] = Field(default_factory=dict)
