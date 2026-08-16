from __future__ import annotations

import os
import sys
import asyncio
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def print_check(name: str, success: bool, details: str = ""):
    symbol = "[PASS]" if success else "[FAIL]"
    print(f"{symbol} {name} {f'({details})' if details else ''}")


async def run_diagnostics():
    print("=" * 60)
    print("JARVIS AI DESKTOP ASSISTANT - DIAGNOSTIC & VERIFICATION SUITE")
    print("=" * 60)

    # 1. Python Version Check
    py_ver = sys.version.split()[0]
    print_check("Python Environment", sys.version_info >= (3, 10), f"Version {py_ver}")

    # 2. Environment Variables Check
    from dotenv import load_dotenv
    load_dotenv()
    gemini_key = os.getenv("GOOGLE_API_KEY", "")
    print_check("Gemini API Key", bool(gemini_key), "Key present" if gemini_key else "Missing GOOGLE_API_KEY in .env")

    # 3. Desktop Automation Dependencies
    try:
        import win32gui
        print_check("Windows API (win32gui)", True, "Available")
    except ImportError:
        print_check("Windows API (win32gui)", False, "win32gui not installed")

    try:
        import pyautogui
        print_check("PyAutoGUI Automation", True, "Available")
    except ImportError:
        print_check("PyAutoGUI Automation", False, "pyautogui not installed")

    try:
        import pywinauto
        print_check("PyWinAuto UI Automation", True, "Available")
    except ImportError:
        print_check("PyWinAuto UI Automation", False, "pywinauto not installed")

    # 4. Playwright Browser Automation
    try:
        from playwright.async_api import async_playwright
        print_check("Playwright Browser Engine", True, "Available")
    except ImportError:
        print_check("Playwright Browser Engine", False, "playwright not installed")

    # 5. Speech Recognition & Audio
    try:
        import speech_recognition as sr
        mics = sr.Microphone.list_microphone_names()
        print_check("SpeechRecognition STT", True, f"Detected {len(mics)} microphone device(s)")
    except Exception as e:
        print_check("SpeechRecognition STT", False, str(e))

    try:
        import pyttsx3
        engine = pyttsx3.init()
        print_check("Offline TTS Engine (pyttsx3)", True, "Engine initialized")
    except Exception as e:
        print_check("Offline TTS Engine (pyttsx3)", False, str(e))

    # 6. Memory Store (ChromaDB + SQLite)
    try:
        from jarvis.memory.store import MemoryStore
        store = MemoryStore()
        store.memory_save("Diagnostic test memory item", "test")
        recalled = store.memory_recall("Diagnostic")
        print_check("Memory Store (ChromaDB/SQLite)", len(recalled.get("memories", [])) > 0, "Read/Write verified")
    except Exception as e:
        print_check("Memory Store (ChromaDB/SQLite)", False, str(e))

    # 7. WhatsApp Desktop App Registry Check
    from jarvis.desktop.app_registry import find_and_launch_app, APP_REGISTRY
    print_check("App Registry", "whatsapp" in APP_REGISTRY, f"{len(APP_REGISTRY)} apps configured")

    # 8. Orchestrator Initialization Test
    try:
        from jarvis.brain.orchestrator import JarvisOrchestrator
        orchestrator = JarvisOrchestrator.from_settings()
        print_check("JARVIS Orchestrator", True, "Agent loop and tool router ready")
    except Exception as e:
        print_check("JARVIS Orchestrator", False, str(e))

    print("=" * 60)
    print("Diagnostic Complete. Ready to operate JARVIS!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_diagnostics())
