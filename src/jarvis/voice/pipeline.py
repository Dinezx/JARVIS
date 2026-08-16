from __future__ import annotations

import asyncio
import os
import tempfile
import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    from gtts import gTTS
    import pygame
    pygame.mixer.init()
except Exception:
    gTTS = None
    pygame = None

try:
    import pyttsx3
except Exception:
    pyttsx3 = None


@dataclass(slots=True)
class VoicePipeline:
    wake_word: str = "jarvis"
    language: str = "en-US"
    voice_active: bool = True
    _engine: any = field(default=None, init=False)

    def __post_init__(self):
        if pyttsx3 is not None and self._engine is None:
            try:
                self._engine = pyttsx3.init()
                self._engine.setProperty("rate", 175)
            except Exception as e:
                logger.warning(f"Failed pyttsx3 init: {e}")

    def toggle_voice_mode(self, enabled: bool | None = None) -> bool:
        self.voice_active = not self.voice_active if enabled is None else enabled
        return self.voice_active

    async def listen(self, timeout: int = 6, phrase_time_limit: int = 10, language: str | None = None) -> str:
        """Listens from microphone and transcribes speech to text in English or Tamil."""
        if not sr:
            return ""

        target_lang = language or self.language

        def _recognize():
            recognizer = sr.Recognizer()
            recognizer.energy_threshold = 200
            recognizer.dynamic_energy_threshold = True

            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.3)
                logger.info(f"🎤 Listening microphone... (Language: {target_lang})")
                try:
                    audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                    try:
                        text = recognizer.recognize_google(audio, language=target_lang)
                        return text.strip()
                    except sr.UnknownValueError:
                        if target_lang != "en-US":
                            return recognizer.recognize_google(audio, language="en-US").strip()
                        return ""
                except Exception as e:
                    logger.debug(f"Speech recognition error: {e}")
                    return ""

        return await asyncio.to_thread(_recognize)

    async def listen_for_wake_word(self, timeout: int = 15) -> bool:
        """Background listener checking for wake word 'hey jarvis' or 'jarvis'."""
        text = await self.listen(timeout=timeout, phrase_time_limit=5)
        if text and self.wake_word.lower() in text.lower():
            return True
        return False

    async def speak(self, text: str, language: str | None = None) -> None:
        """Speaks text aloud using gTTS (supporting Tamil & English) or pyttsx3 offline."""
        if not self.voice_active or not text.strip():
            return

        lang_code = "ta" if ("ta" in (language or self.language).lower() or any('\u0b80' <= c <= '\u0bff' for c in text)) else "en"

        def _do_speak():
            if gTTS is not None and pygame is not None:
                try:
                    tts = gTTS(text=text, lang=lang_code, slow=False)
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                        temp_path = fp.name
                        tts.save(temp_path)

                    pygame.mixer.music.load(temp_path)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        pygame.time.Clock().tick(10)
                    pygame.mixer.music.unload()
                    os.remove(temp_path)
                    return
                except Exception as e:
                    logger.warning(f"gTTS playback failed: {e}")

            if self._engine:
                try:
                    self._engine.say(text)
                    self._engine.runAndWait()
                except Exception as e:
                    logger.error(f"pyttsx3 playback failed: {e}")

        await asyncio.to_thread(_do_speak)
