from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from jarvis.brain.orchestrator import JarvisOrchestrator
from jarvis.models.schemas import UserRequest
from jarvis.config.loader import load_settings

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("jarvis")


async def run_cli_prompt(orchestrator: JarvisOrchestrator, prompt: str) -> None:
    req = UserRequest(text=prompt, source="cli")
    result = await orchestrator.handle_request(req, confirmed=True)
    print("\n" + "=" * 50)
    print(f"🤖 JARVIS: {result.get('response')}")
    print("=" * 50 + "\n")


async def run_interactive_loop(orchestrator: JarvisOrchestrator, voice_mode: bool = False) -> None:
    print("=" * 60)
    print("🤖 JARVIS PERSONAL AI DESKTOP ASSISTANT ACTIVE")
    print("Commands: Type your request, say 'hey jarvis', or type 'exit' / 'quit'.")
    print("=" * 60)

    await orchestrator.start()

    while True:
        try:
            user_input = ""

            if voice_mode:
                wake = await orchestrator.voice.listen_for_wake_word()
                if wake:
                    print("🎤 Wake word detected! Listening for command...")
                    user_input = await orchestrator.voice.listen()

            if not user_input:
                user_input = input("\n👤 You > ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit"]:
                print("👋 Goodbye!")
                break

            req = UserRequest(text=user_input, source="interactive")
            res = await orchestrator.handle_request(req, confirmed=True, speak_response=True)
            print(f"\n🤖 JARVIS > {res.get('response')}")

        except (KeyboardInterrupt, EOFError):
            print("\nShutting down JARVIS.")
            break


def main() -> None:
    parser = argparse.ArgumentParser(description="JARVIS AI Desktop Assistant")
    parser.add_argument("--prompt", type=str, help="Single command prompt to execute")
    parser.add_argument("--voice", action="store_true", help="Enable continuous voice listening mode")
    parser.add_argument("--gui", action="store_true", help="Launch PySide6 GUI interface")
    args = parser.parse_args()

    if args.gui:
        try:
            from PySide6.QtWidgets import QApplication
            from jarvis.desktop.ui import JarvisMainWindow
            app = QApplication(sys.argv)
            window = JarvisMainWindow()
            window.show()
            sys.exit(app.exec())
        except Exception as e:
            logger.error(f"Failed to launch GUI: {e}")

    orchestrator = JarvisOrchestrator.from_settings()

    if args.prompt:
        asyncio.run(run_cli_prompt(orchestrator, args.prompt))
    else:
        asyncio.run(run_interactive_loop(orchestrator, voice_mode=args.voice))


if __name__ == "__main__":
    main()
