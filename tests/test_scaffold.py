import asyncio

from jarvis.config.loader import load_settings
from jarvis.models.schemas import UserRequest
from jarvis.planner.planner import RuleBasedPlanner


def test_settings_loads() -> None:
    settings = load_settings()
    assert settings.app.mode.value in {"text", "ui", "api"}


def test_planner_creates_plan() -> None:
    planner = RuleBasedPlanner()
    plan = asyncio.run(planner.create_plan(UserRequest(text="open notepad")))
    assert plan.intent == "general_assistant"
