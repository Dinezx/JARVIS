from __future__ import annotations

import asyncio
import os
import tempfile
from dataclasses import dataclass, field
import logging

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
class VoiceService:
    wake_word: str = "hey jarvis"
    language: str = "en-US"  # 'en-US' or 'ta-IN'
    _engine: any = field(default=None, init=False)

    def __post_init__(self):
        if pyttsx3 is not None and self._engine is None:
            try:
                self._engine = pyttsx3.init()
                self._engine.setProperty("rate", 175)
            except Exception as e:
                logger.warning(f"Failed to initialize pyttsx3: {e}")

    def is_stt_available(self) -> bool:
        return sr is not None

    def is_tts_available(self) -> bool:
        return (gTTS is not None and pygame is not None) or self._engine is not None

    async def listen(self, timeout: int = 5, phrase_time_limit: int = 8, language: str | None = None) -> str:
        """Listens from microphone and transcribes speech to text in English or Tamil."""
        if not sr:
            return ""

        target_lang = language or self.language

        def _recognize():
            recognizer = sr.Recognizer()
            recognizer.energy_threshold = 300
            recognizer.dynamic_energy_threshold = True

            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                logger.info(f"Listening... (Language: {target_lang})")
                try:
                    audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                    # Attempt recognition in target language, with fallback
                    try:
                        text = recognizer.recognize_google(audio, language=target_lang)
                        return text.strip()
                    except sr.UnknownValueError:
                        if target_lang != "en-US":
                            # Try English fallback
                            return recognizer.recognize_google(audio, language="en-US").strip()
                        raise
                except (sr.WaitTimeoutError, sr.UnknownValueError):
                    return ""
                except Exception as exc:
                    logger.error(f"STT error: {exc}")
                    return ""

        return await asyncio.to_thread(_recognize)

    async def speak(self, text: str, language: str | None = None) -> None:
        """Speaks text aloud using gTTS (supporting Tamil & English) or pyttsx3 offline."""
        if not text.strip():
            return

        lang_code = "ta" if ("ta" in (language or self.language).lower() or any('\u0b80' <= c <= '\u0bff' for c in text)) else "en"

        def _speak_gtts():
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
                return True
            except Exception as e:
                logger.warning(f"gTTS speak failed, falling back to pyttsx3: {e}")
                return False

        def _speak_pyttsx3():
            if self._engine:
                try:
                    self._engine.say(text)
                    self._engine.runAndWait()
                except Exception as e:
                    logger.error(f"pyttsx3 speak failed: {e}")

        def _do_speak():
            if gTTS is not None and pygame is not None:
                success = _speak_gtts()
                if not success:
                    _speak_pyttsx3()
            else:
                _speak_pyttsx3()

        await asyncio.to_thread(_do_speak)
