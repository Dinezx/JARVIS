from __future__ import annotations

import pytest
from jarvis.voice.pipeline import VoicePipeline


def test_voice_pipeline_toggle():
    pipeline = VoicePipeline()
    assert pipeline.voice_active is True
    pipeline.toggle_voice_mode(False)
    assert pipeline.voice_active is False
    pipeline.toggle_voice_mode(True)
    assert pipeline.voice_active is True
