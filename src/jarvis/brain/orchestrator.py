from __future__ import annotations

from dataclasses import dataclass
import logging

from jarvis.ai.factory import AIProviderFactory
from jarvis.ai.providers import AIProvider
from jarvis.ai.stub import StubAIProvider
from jarvis.config.loader import load_settings
from jarvis.browser.service import BrowserService
from jarvis.brain.executor import TaskExecutor
from jarvis.desktop.controller import DesktopController
from jarvis.desktop.whatsapp import WhatsAppService
from jarvis.filesystem.service import FileSystemService
from jarvis.memory.service import MemoryService
from jarvis.planner.planner import RuleBasedPlanner
from jarvis.models.schemas import UserRequest
from jarvis.plugins.registry import PluginRegistry
from jarvis.terminal.service import TerminalService
from jarvis.tools.router import ToolRouter
from jarvis.vision.service import VisionService
from jarvis.voice.service import VoiceService

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class JarvisOrchestrator:
    settings: object
    planner: RuleBasedPlanner
    memory: MemoryService
    plugins: PluginRegistry
    tools: ToolRouter
    ai: AIProvider
    executor: TaskExecutor
    desktop: DesktopController
    whatsapp: WhatsAppService
    browser: BrowserService
    terminal: TerminalService
    filesystem: FileSystemService
    vision: VisionService
    voice: VoiceService
    provider_diagnostics: list[str]

    @classmethod
    def from_settings(cls, settings: object | None = None) -> JarvisOrchestrator:
        resolved = settings or load_settings()
        provider_name = getattr(resolved.provider, "name", "gemini")
        provider_resolution = AIProviderFactory(provider_name=provider_name).create_with_diagnostics(resolved)

        desktop = DesktopController()
        whatsapp = WhatsAppService(desktop=desktop)
        voice = VoiceService()

        return cls(
            settings=resolved,
            planner=RuleBasedPlanner(),
            memory=MemoryService.from_settings(resolved),
            plugins=PluginRegistry(),
            tools=ToolRouter(),
            ai=provider_resolution.provider,
            executor=TaskExecutor(tools=ToolRouter(), confirm_dangerous_actions=True),
            desktop=desktop,
            whatsapp=whatsapp,
            browser=BrowserService(),
            terminal=TerminalService(),
            filesystem=FileSystemService(),
            vision=VisionService(),
            voice=voice,
            provider_diagnostics=provider_resolution.diagnostics,
        )

    async def start(self) -> None:
        await self.memory.initialize()

        # Register all tools with handler functions
        self.tools.register("open_application", lambda p: self.desktop.open_application(p["application"]))
        self.tools.register("send_whatsapp_message", lambda p: self.whatsapp.send_message(p["contact"], p["message"]))
        self.tools.register(
            "read_whatsapp_messages",
            lambda p: self.whatsapp.read_chat(p["contact"]) if p.get("contact") else self.whatsapp.read_new_messages(),
        )
        self.tools.register("type_text", lambda p: self.desktop.type_text(p["text"], press_enter=p.get("press_enter", False)))
        self.tools.register("press_key", lambda p: self.desktop.press_key(p["key"]))
        self.tools.register("focus_window", lambda p: self.desktop.focus_window(p["title"]))
        self.tools.register("run_command", lambda p: self.terminal.run(p["command"]))
        self.tools.register("open_url", lambda p: self.browser.open_url(p["url"]))
        self.tools.register("capture_screenshot", lambda p: self.desktop.capture_screenshot())
        self.tools.register("delete_file", lambda p: self.filesystem.delete_file(p["path"]))

        self.executor.tools = self.tools

    async def handle_request(self, request: UserRequest, *, confirmed: bool = False, speak_response: bool = True) -> dict:
        intent = await self.ai.understand(request)
        plan = await self.ai.plan(request)

        if self._plan_indicates_provider_failure(plan):
            fallback = self._resolve_fallback_provider()
            if fallback is not None and fallback is not self.ai:
                self.provider_diagnostics.append(f"Switched provider to {type(fallback).__name__}")
                self.ai = fallback
                return await self.handle_request(request, confirmed=confirmed, speak_response=speak_response)

        response = await self.ai.respond(request, plan)
        execution = await self.executor.execute(plan, confirmed=confirmed)

        if speak_response and response:
            # Speak AI response aloud asynchronously
            await self.voice.speak(response)

        return {
            "intent": intent,
            "plan": plan.model_dump(),
            "response": response,
            "execution": execution.model_dump(),
        }

    def _plan_indicates_provider_failure(self, plan) -> bool:
        text = " ".join(plan.risks).lower()
        current_provider = type(self.ai).__name__.lower()
        return current_provider != "stubaiprovider" and (
            "provider error:" in text
            or "quota/rate limit reached" in text
            or "insufficient_quota" in text
            or "request failed" in text
            or "unavailable" in text
        )

    def _resolve_fallback_provider(self) -> AIProvider | None:
        fallback_names = ["gemini", "openai", "anthropic", "stub"]
        for fallback_name in fallback_names:
            resolution = AIProviderFactory(provider_name=fallback_name).create_with_diagnostics(self.settings)
            if not isinstance(resolution.provider, StubAIProvider) or fallback_name == "stub":
                return resolution.provider
        return None
