"""#648: the "Require User Authentication" toggle was removed.

Only the template layer honoured it; the API never did, so disabling it left
the app unusable (every page rendered as admin, every /api call returned 401).
Authentication is now unconditionally required, and a stale stored
``require_authentication=false`` must have no effect.
"""

import asyncio
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[2]


def test_settings_page_has_no_auth_toggle():
    html = (ROOT / "frontend/templates/settings.html").read_text()
    assert 'id="require_authentication"' not in html
    assert "getElementById('require_authentication')" not in html


def test_main_js_does_not_read_auth_toggle():
    js = (ROOT / "frontend/static/main.js").read_text()
    assert "getElementById('require_authentication')" not in js


def test_template_system_never_reads_the_setting():
    src = (ROOT / "src/api/fastapi/template_system.py").read_text()
    assert 'get_bool("require_authentication"' not in src


@pytest.mark.parametrize("stored", ["false", "False", "0", False])
def test_stale_disabled_setting_still_requires_login(stored):
    from src.api.fastapi import template_system

    fake_settings = MagicMock()
    fake_settings.get_bool.return_value = False
    fake_settings.get.return_value = stored

    async def no_user(_request):
        return None

    with patch.object(template_system, "settings", fake_settings), patch.object(
        template_system, "_current_template_user", no_user
    ):
        with pytest.raises(HTTPException) as exc:
            asyncio.run(template_system.require_authentication(MagicMock()))
    assert exc.value.status_code == 302
    assert exc.value.headers["Location"] == "/auth/login"
