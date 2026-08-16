from __future__ import annotations

from dataclasses import dataclass, field
from jarvis.voice.pipeline import VoicePipeline


@dataclass(slots=True)
class VoiceService:
    pipeline: VoicePipeline = field(default_factory=VoicePipeline)

    def is_available(self) -> bool:
        return True

    async def listen(self, language: str = "en-US") -> str:
        return await self.pipeline.listen(language=language)

    async def speak(self, text: str, language: str = "en-US") -> None:
        await self.pipeline.speak(text, language=language)

    async def listen_for_wake_word(self) -> bool:
        return await self.pipeline.listen_for_wake_word()
