from __future__ import annotations

import pytest
from jarvis.tools.registry import TOOL_SCHEMAS
from jarvis.security.permissions import PermissionPolicy, RiskLevel


def test_tool_schemas_present():
    assert len(TOOL_SCHEMAS) >= 20
    names = [t["name"] for t in TOOL_SCHEMAS]
    assert "launch_app" in names
    assert "whatsapp_send_message" in names
    assert "browser_open" in names


def test_permission_policy_evaluations():
    policy = PermissionPolicy()

    # Read only
    eval_ro = policy.evaluate("list_windows")
    assert eval_ro.risk_level == RiskLevel.READ_ONLY
    assert not eval_ro.requires_confirmation

    # External send
    eval_ext = policy.evaluate("whatsapp_send_message")
    assert eval_ext.risk_level == RiskLevel.EXTERNAL_SEND
    assert eval_ext.requires_confirmation

    # Destructive
    eval_dest = policy.evaluate("file_delete")
    assert eval_dest.risk_level == RiskLevel.DESTRUCTIVE
    assert eval_dest.requires_confirmation
