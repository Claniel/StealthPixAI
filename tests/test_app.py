"""Smoke tests for the Streamlit interface (no browser needed)."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

ROOT = str(Path(__file__).resolve().parent.parent)


def _script(root: str, page: str) -> None:
    import sys

    for path in (root, root + "/src"):
        if path not in sys.path:
            sys.path.insert(0, path)
    from webapp.main import run

    run(default=page)


def _run(page: str = "home", accepted: bool = False) -> AppTest:
    app = AppTest.from_function(_script, args=(ROOT, page), default_timeout=30)
    if accepted:
        app.session_state["spx_terms_accepted"] = "2026-12-19"
    app.run()
    assert not app.exception, app.exception
    return app


def _labels(app: AppTest) -> list[str]:
    return [button.label for button in app.button]


def test_home_renders():
    assert "Wipe session" in _labels(_run())


@pytest.mark.parametrize("page", ["encode", "decode", "scan"])
def test_tools_are_locked_until_rules_are_accepted(page):
    assert "Accept and unlock" in _labels(_run(page))


def test_encode_validates_missing_inputs():
    app = _run("encode", accepted=True)
    assert "Accept and unlock" not in _labels(app)
    next(b for b in app.button if b.label == "Encrypt & embed").click().run()
    assert not app.exception
    assert any("Upload a PNG" in error.value for error in app.error)


def test_wipe_keeps_acceptance():
    app = _run("encode", accepted=True)
    next(b for b in app.button if b.label == "Wipe session").click().run()
    assert not app.exception
    assert "Accept and unlock" not in _labels(app)


@pytest.mark.parametrize("page", ["decode", "scan", "manual", "rules"])
def test_pages_render(page):
    _run(page, accepted=True)
