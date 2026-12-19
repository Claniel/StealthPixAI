"""Session helpers: widget keys that can be reset and in-memory results."""

from __future__ import annotations

import streamlit as st

_NONCE = "spx_nonce"
RESULT_KEYS = ("spx_enc_result", "spx_dec_result")


def wkey(name: str) -> str:
    """Widget key that changes after a wipe, so every input starts empty again."""
    return f"{name}_{st.session_state.get(_NONCE, 0)}"


def drop(key: str) -> None:
    st.session_state.pop(key, None)


def wipe() -> None:
    """Forget all inputs and results of this session (rules acceptance is kept)."""
    for key in RESULT_KEYS:
        st.session_state.pop(key, None)
    st.session_state[_NONCE] = st.session_state.get(_NONCE, 0) + 1
    st.session_state["spx_wiped"] = True
