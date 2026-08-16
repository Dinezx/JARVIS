from __future__ import annotations

import pytest
from jarvis.apps.whatsapp import WhatsAppAgent


def test_whatsapp_agent_methods():
    wa = WhatsAppAgent()
    unread = wa.whatsapp_get_unread_count()
    assert unread["success"] is True
