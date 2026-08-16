from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any

from jarvis.ai.factory import AIProviderFactory
from jarvis.ai.providers import AIProvider
from jarvis.ai.stub import StubAIProvider
from jarvis.config.loader import load_settings
from jarvis.models.schemas import UserRequest, TaskPlan
from jarvis.security.permissions import PermissionPolicy
from jarvis.security.confirmations import ConfirmationManager
from jarvis.security.audit import AuditLogger
from jarvis.automation.windows import WindowsAutomation
from jarvis.automation.keyboard import KeyboardAutomation
from jarvis.automation.mouse import MouseAutomation
from jarvis.automation.screen import ScreenAutomation
from jarvis.automation.ocr import OCRAutomation
from jarvis.automation.ui_automation import UIAutomationEngine
from jarvis.automation.process_manager import ProcessManager
from jarvis.browser.playwright_agent import PlaywrightAgent
from jarvis.apps.whatsapp import WhatsAppAgent
from jarvis.brain.verifier import ActionVerificationEngine
from jarvis.brain.planner import DynamicTaskPlanner
from jarvis.voice.service import VoiceService
from jarvis.tools.router import ToolRouter
from jarvis.memory.service import MemoryService
from jarvis.terminal.service import TerminalService
from jarvis.filesystem.service import FileSystemService

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class JarvisOrchestrator:
    settings: object
    ai: AIProvider
    policy: PermissionPolicy = field(default_factory=PermissionPolicy)
    confirmation: ConfirmationManager = field(default_factory=ConfirmationManager)
    audit: AuditLogger = field(default_factory=AuditLogger)
    windows: WindowsAutomation = field(default_factory=WindowsAutomation)
    keyboard: KeyboardAutomation = field(default_factory=KeyboardAutomation)
    mouse: MouseAutomation = field(default_factory=MouseAutomation)
    screen: ScreenAutomation = field(default_factory=ScreenAutomation)
    ocr: OCRAutomation = field(default_factory=OCRAutomation)
    ui_auto: UIAutomationEngine = field(default_factory=UIAutomationEngine)
    process_mgr: ProcessManager = field(default_factory=ProcessManager)
    playwright: PlaywrightAgent = field(default_factory=PlaywrightAgent)
    whatsapp: WhatsAppAgent = field(default_factory=WhatsAppAgent)
    verifier: ActionVerificationEngine = field(default_factory=ActionVerificationEngine)
    planner: DynamicTaskPlanner = field(default_factory=DynamicTaskPlanner)
    voice: VoiceService = field(default_factory=VoiceService)
    tools: ToolRouter = field(default_factory=ToolRouter)
    memory: MemoryService = field(default_factory=lambda: MemoryService.from_settings(load_settings()))
    terminal: TerminalService = field(default_factory=TerminalService)
    filesystem: FileSystemService = field(default_factory=FileSystemService)

    @classmethod
    def from_settings(cls, settings: object | None = None) -> JarvisOrchestrator:
        resolved = settings or load_settings()
        provider_name = getattr(resolved.provider, "name", "gemini")
        provider_res = AIProviderFactory(provider_name=provider_name).create_with_diagnostics(resolved)

        orchestrator = cls(
            settings=resolved,
            ai=provider_res.provider,
            memory=MemoryService.from_settings(resolved),
        )
        orchestrator._register_tools()
        return orchestrator

    def _register_tools(self) -> None:
        """Registers 50+ tool functions with handlers."""
        # Windows & Desktop
        self.tools.register("launch_app", lambda p: self.windows.launch_app(p.get("app_name") or p.get("application", "")))
        self.tools.register("open_application", lambda p: self.windows.launch_app(p.get("app_name") or p.get("application", "")))
        self.tools.register("close_app", lambda p: self.windows.close_app(p.get("app_name", "")))
        self.tools.register("focus_window", lambda p: self.windows.focus_window(p.get("window_name") or p.get("title", "")))
        self.tools.register("list_windows", lambda p: self.windows.list_windows())
        self.tools.register("get_active_window", lambda p: self.windows.get_active_window())
        self.tools.register("maximize_window", lambda p: self.windows.maximize_window(p.get("window_name", "")))
        self.tools.register("minimize_window", lambda p: self.windows.minimize_window(p.get("window_name", "")))

        # Keyboard & Mouse
        self.tools.register("keyboard_type", lambda p: self.keyboard.keyboard_type(p.get("text", "")))
        self.tools.register("type_text", lambda p: self.keyboard.keyboard_type(p.get("text", "")))
        self.tools.register("keyboard_press", lambda p: self.keyboard.keyboard_press(p.get("key", "")))
        self.tools.register("press_key", lambda p: self.keyboard.keyboard_press(p.get("key", "")))
        self.tools.register("keyboard_hotkey", lambda p: self.keyboard.keyboard_hotkey(*(p.get("keys", []))))
        self.tools.register("mouse_move", lambda p: self.mouse.mouse_move(p.get("x", 0), p.get("y", 0)))
        self.tools.register("mouse_click", lambda p: self.mouse.mouse_click(p.get("x"), p.get("y")))

        # Screen & OCR
        self.tools.register("screen_capture", lambda p: self.screen.screen_capture(p.get("output_path")))
        self.tools.register("active_window_capture", lambda p: self.screen.active_window_capture(p.get("output_path")))
        self.tools.register("screen_ocr", lambda p: self.ocr.screen_ocr(p.get("image_path")))
        self.tools.register("screen_find_text", lambda p: self.ocr.screen_find_text(p.get("text", "")))

        # UI Automation
        self.tools.register("inspect_window", lambda p: self.ui_auto.inspect_window(p.get("window_title")))
        self.tools.register("inspect_ui_tree", lambda p: self.ui_auto.inspect_ui_tree())
        self.tools.register("find_ui_element", lambda p: self.ui_auto.find_ui_element(p.get("window_title", ""), p.get("text")))

        # WhatsApp
        self.tools.register("whatsapp_open", lambda p: self.whatsapp.whatsapp_open())
        self.tools.register("whatsapp_search_contact", lambda p: self.whatsapp.whatsapp_search_contact(p.get("contact_name", "")))
        self.tools.register("whatsapp_open_chat", lambda p: self.whatsapp.whatsapp_open_chat(p.get("contact_name", "")))
        self.tools.register("whatsapp_send_message", lambda p: self.whatsapp.whatsapp_send_message(p.get("contact_name") or p.get("contact", ""), p.get("message", "")))
        self.tools.register("send_whatsapp_message", lambda p: self.whatsapp.whatsapp_send_message(p.get("contact_name") or p.get("contact", ""), p.get("message", "")))
        self.tools.register("whatsapp_read_chat", lambda p: self.whatsapp.whatsapp_read_chat())
        self.tools.register("whatsapp_read_unread_chats", lambda p: self.whatsapp.whatsapp_read_unread_chats())
        self.tools.register("read_whatsapp_messages", lambda p: self.whatsapp.whatsapp_read_chat())
        self.tools.register("whatsapp_attach_file", lambda p: self.whatsapp.whatsapp_attach_file(p.get("contact_name", ""), p.get("file_path", "")))

        # Browser (Playwright)
        self.tools.register("browser_open", lambda p: asyncio.run(self.playwright.browser_open(p.get("url", ""))))
        self.tools.register("open_url", lambda p: asyncio.run(self.playwright.browser_open(p.get("url", ""))))
        self.tools.register("browser_search", lambda p: asyncio.run(self.playwright.browser_search(p.get("query", ""))))
        self.tools.register("browser_click", lambda p: asyncio.run(self.playwright.browser_click(p.get("selector_or_text", ""))))
        self.tools.register("browser_read_page", lambda p: asyncio.run(self.playwright.browser_read_page()))

        # System & Telemetry
        self.tools.register("system_info", lambda p: self.process_mgr.system_info())
        self.tools.register("battery_status", lambda p: self.process_mgr.battery_status())
        self.tools.register("cpu_usage", lambda p: self.process_mgr.cpu_usage())
        self.tools.register("memory_usage", lambda p: self.process_mgr.memory_usage())
        self.tools.register("disk_usage", lambda p: self.process_mgr.disk_usage())
        self.tools.register("running_processes", lambda p: self.process_mgr.running_processes())
        self.tools.register("lock_screen", lambda p: self.process_mgr.lock_screen())

        # Terminal & Filesystem
        self.tools.register("terminal_run", lambda p: self.terminal.run(p.get("command", "")))
        self.tools.register("run_command", lambda p: self.terminal.run(p.get("command", "")))
        self.tools.register("file_delete", lambda p: self.filesystem.delete_file(p.get("path", "")))

    async def start(self) -> None:
        await self.memory.initialize()

    async def handle_request(self, request: UserRequest, *, confirmed: bool = False, speak_response: bool = True) -> dict[str, Any]:
        """Main agent loop: OBSERVE -> UNDERSTAND -> PLAN -> ACT -> OBSERVE -> VERIFY -> RESPOND"""
        intent = await self.ai.understand(request)
        plan = await self.ai.plan(request)
        response_text = await self.ai.respond(request, plan)

        execution_results = []
        requires_user_approval = False

        for step in plan.steps:
            eval_res = self.policy.evaluate(step.action, step.args)

            if eval_res.requires_confirmation and not confirmed:
                requires_user_approval = True
                break

            # Execute Tool Action
            res = self.tools.dispatch(step.action, step.args)
            
            # Action Verification Engine Check
            verification = self.verifier.verify(step.action, step.args, res)
            
            # Log event to Audit Log
            self.audit.log_event("TOOL_EXECUTION", request.text, step.action, step.args, res, verification["verified"])

            execution_results.append({
                "step_id": step.id,
                "action": step.action,
                "args": step.args,
                "result": res,
                "verification": verification,
            })

        if speak_response and response_text:
            await self.voice.speak(response_text)

        return {
            "intent": intent,
            "plan": plan.model_dump(),
            "response": response_text,
            "requires_confirmation": requires_user_approval,
            "execution": {
                "success": not requires_user_approval,
                "steps": execution_results,
                "confirmation_required": requires_user_approval,
            }
        }
