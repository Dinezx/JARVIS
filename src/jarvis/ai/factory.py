from __future__ import annotations

from dataclasses import dataclass
from typing import NamedTuple

from jarvis.ai.providers import AIProvider
from jarvis.ai.stub import StubAIProvider
from jarvis.models.schemas import Settings


class ProviderResolution(NamedTuple):
    provider: AIProvider
    diagnostics: list[str]


@dataclass(slots=True)
class AIProviderFactory:
    provider_name: str = "stub"

    def create(self, settings: Settings | None = None) -> AIProvider:
        return self.create_with_diagnostics(settings).provider

    def create_with_diagnostics(self, settings: Settings | None = None) -> ProviderResolution:
        normalized = self.provider_name.strip().lower()
        diagnostics: list[str] = []

        if normalized in {"stub", "mock", "local"}:
            diagnostics.append("provider set to stub/local/mock")
            return ProviderResolution(StubAIProvider(), diagnostics)
        if normalized in {"openai", "gpt", "chatgpt"}:
            from jarvis.ai.openai_provider import OpenAIProvider

            provider = OpenAIProvider.from_settings(settings)
            if provider is not None:
                diagnostics.append("openai provider initialized successfully")
                return ProviderResolution(provider, diagnostics)
            diagnostics.append("openai provider unavailable: missing openai SDK or OPENAI_API_KEY")
            return ProviderResolution(StubAIProvider(), diagnostics)
        if normalized in {"anthropic", "claude"}:
            from jarvis.ai.anthropic_provider import AnthropicProvider

            provider = AnthropicProvider.from_settings(settings)
            if provider is not None:
                diagnostics.append("anthropic provider initialized successfully")
                return ProviderResolution(provider, diagnostics)
            diagnostics.append("anthropic provider unavailable: missing anthropic SDK or ANTHROPIC_API_KEY")
            return ProviderResolution(StubAIProvider(), diagnostics)
        if normalized in {"gemini", "google", "google-gemini"}:
            from jarvis.ai.gemini_provider import GeminiProvider

            provider = GeminiProvider.from_settings(settings)
            if provider is not None:
                diagnostics.append("gemini provider initialized successfully")
                return ProviderResolution(provider, diagnostics)
            diagnostics.append("gemini provider unavailable: missing google-generativeai SDK or GOOGLE_API_KEY")
            return ProviderResolution(StubAIProvider(), diagnostics)
        if normalized in {"ollama", "local-llm"}:
            from jarvis.ai.ollama_provider import OllamaProvider

            provider = OllamaProvider.from_settings(settings)
            if provider is not None:
                diagnostics.append("ollama provider initialized successfully")
                return ProviderResolution(provider, diagnostics)
            diagnostics.append("ollama provider unavailable: missing ollama SDK or local Ollama server")
            return ProviderResolution(StubAIProvider(), diagnostics)

        diagnostics.append(f"unknown provider '{self.provider_name}', using stub")
        return ProviderResolution(StubAIProvider(), diagnostics)


