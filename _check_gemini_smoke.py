import asyncio
import os
import sys

sys.path.insert(0, r'd:\Personal AI\src')

from jarvis.ai.gemini_provider import GeminiProvider
from jarvis.config.loader import load_settings
from jarvis.models.schemas import UserRequest

async def main() -> None:
    os.environ['JARVIS_PROVIDER'] = 'gemini'
    settings = load_settings()
    provider = GeminiProvider.from_settings(settings)
    print('PROVIDER=' + type(provider).__name__ if provider else 'PROVIDER=None', flush=True)
    if provider is None:
        return
    intent = await asyncio.wait_for(provider.understand(UserRequest(text='open notepad')), timeout=20)
    print('INTENT=' + intent, flush=True)
    plan = await asyncio.wait_for(provider.plan(UserRequest(text='open notepad')), timeout=20)
    print('STEPS=' + str(len(plan.steps)), flush=True)
    print('RISKS=' + str(plan.risks), flush=True)

asyncio.run(main())
