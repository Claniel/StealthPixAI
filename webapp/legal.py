"""Rules of use: documents, acceptance gate, and session state helpers."""

from __future__ import annotations

import re
from pathlib import Path

import streamlit as st

from . import theme

ROOT = Path(__file__).resolve().parent.parent
TERMS_PATH = ROOT / "TERMS.md"
PRIVACY_PATH = ROOT / "PRIVACY.md"
TERMS_VERSION = "2026-12-19"
_ACCEPTED_KEY = "spx_terms_accepted"


_REPO_LINK = re.compile(r"\[([^\]]+)\]\((?:LICENSE|PRIVACY\.md|SECURITY\.md|TERMS\.md)\)")


def read_document(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    # Links to repository files work on GitHub but not inside the app: show them as bold text.
    return _REPO_LINK.sub(r"**\1**", text)


def accepted() -> bool:
    return st.session_state.get(_ACCEPTED_KEY) == TERMS_VERSION


def accept() -> None:
    st.session_state[_ACCEPTED_KEY] = TERMS_VERSION


def revoke() -> None:
    st.session_state.pop(_ACCEPTED_KEY, None)


RULES_SUMMARY = [
    ("Use it only for lawful purposes, where you live and where the recipient lives.", "ok"),
    ("Use only images you own or have permission to use.", "ok"),
    ("Never hide illegal content, malware, stolen data, or anything that harms people.", "bad"),
    ("Do not bypass the security rules of a network, employer, or school without permission.", "bad"),
    ("Encryption hides the content, not the fact that pixels changed.", "warn"),
    ("Lost password = lost message. Nobody can recover it.", "warn"),
    ("Nothing is stored: data lives in memory for your session only.", "info"),
]


def require_acceptance() -> bool:
    """Show the rules gate until the visitor accepts. Returns True when the tool may be used."""
    if accepted():
        return True

    theme.terminal(
        [("ACCESS CONTROL :: rules of use must be accepted before the tools unlock", "warn")]
        + [(text, kind) for text, kind in RULES_SUMMARY],
        title="stealthpix@local: ~/rules",
    )
    with st.expander("Read the full Terms of Use"):
        st.markdown(read_document(TERMS_PATH))
    with st.expander("Read the Privacy Notice"):
        st.markdown(read_document(PRIVACY_PATH))
    acceptance_form()
    return False


def acceptance_form() -> None:
    with st.form("spx_terms_gate", border=True):
        agree_terms = st.checkbox("I have read and agree to the Terms of Use and the Privacy Notice.")
        agree_lawful = st.checkbox(
            "I will use StealthPixAI only for lawful purposes and only with images I have the right to use."
        )
        submitted = st.form_submit_button("Accept and unlock", type="primary", icon=":material/lock_open:")
    if submitted:
        if agree_terms and agree_lawful:
            accept()
            st.rerun()
        else:
            st.error("Tick both boxes to continue.")
