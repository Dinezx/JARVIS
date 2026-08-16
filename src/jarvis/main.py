from __future__ import annotations

import argparse
import asyncio
import json

from jarvis.brain.orchestrator import JarvisOrchestrator
from jarvis.config.loader import load_settings
from jarvis.desktop.ui import create_application, create_window
from jarvis.models.schemas import UserRequest
from jarvis.utils.logging import configure_logging, get_logger


logger = get_logger(__name__)


async def run_async() -> int:
    settings = load_settings()
    configure_logging(settings.logging.level)

    orchestrator = JarvisOrchestrator.from_settings(settings)
    logger.info("booting jarvis", extra={"mode": settings.app.mode})
    for diagnostic in orchestrator.provider_diagnostics:
        logger.info(diagnostic)
    await orchestrator.start()

    return 0


def run_ui() -> int:
    app = create_application()
    window = create_window()
    if app is None or window is None:
        raise RuntimeError("PySide6 is not installed, so UI mode cannot start")
    window.show()
    return app.exec()


async def run_prompt(prompt: str) -> int:
    settings = load_settings()
    configure_logging(settings.logging.level)

    orchestrator = JarvisOrchestrator.from_settings(settings)
    for diagnostic in orchestrator.provider_diagnostics:
        logger.info(diagnostic)
    await orchestrator.start()
    result = await orchestrator.handle_request(UserRequest(text=prompt))
    result["provider_diagnostics"] = orchestrator.provider_diagnostics
    print(json.dumps(result, indent=2, default=str))
    return 0


async def run_prompt_confirmed(prompt: str) -> int:
    settings = load_settings()
    configure_logging(settings.logging.level)

    orchestrator = JarvisOrchestrator.from_settings(settings)
    for diagnostic in orchestrator.provider_diagnostics:
        logger.info(diagnostic)
    await orchestrator.start()
    result = await orchestrator.handle_request(UserRequest(text=prompt), confirmed=True)
    result["provider_diagnostics"] = orchestrator.provider_diagnostics
    print(json.dumps(result, indent=2, default=str))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="JARVIS desktop assistant")
    parser.add_argument("--config", default=None, help="Path to config file")
    parser.add_argument("--mode", default=None, choices=["text", "ui", "api"])
    parser.add_argument("--prompt", default=None, help="Run a single prompt through the assistant")
    parser.add_argument("--confirm", action="store_true", help="Approve confirmation-required actions for the prompt run")
    args = parser.parse_args()

    if args.config or args.mode:
        logger.info("runtime overrides supplied", extra={"config": args.config, "mode": args.mode})

    if args.mode == "ui":
        return run_ui()

    if args.prompt:
        if args.confirm:
            return asyncio.run(run_prompt_confirmed(args.prompt))
        return asyncio.run(run_prompt(args.prompt))

    return asyncio.run(run_async())
