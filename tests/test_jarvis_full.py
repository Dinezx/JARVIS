import pytest
from jarvis.config.loader import load_settings
from jarvis.brain.orchestrator import JarvisOrchestrator
from jarvis.desktop.controller import DesktopController
from jarvis.desktop.whatsapp import WhatsAppService
from jarvis.voice.service import VoiceService


def test_orchestrator_initialization():
    settings = load_settings()
    orchestrator = JarvisOrchestrator.from_settings(settings)
    assert orchestrator is not None
    assert orchestrator.windows is not None
    assert orchestrator.whatsapp is not None
    assert orchestrator.voice is not None


def test_desktop_controller_list_windows():
    controller = DesktopController()
    res = controller.list_open_windows()
    assert res["success"] is True
    assert isinstance(res["windows"], list)


def test_whatsapp_service_instantiation():
    controller = DesktopController()
    whatsapp = WhatsAppService(desktop=controller)
    assert whatsapp is not None


def test_voice_service_instantiation():
    voice = VoiceService()
    assert voice is not None
    assert voice.pipeline.wake_word == "jarvis"
