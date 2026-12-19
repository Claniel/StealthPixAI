"""Registry of the app's pages so views can link to each other."""

from __future__ import annotations

import streamlit as st

PAGES: dict[str, st.Page] = {}


def register(key: str, page: st.Page) -> st.Page:
    PAGES[key] = page
    return page


def link(key: str, label: str, icon: str | None = None) -> None:
    st.page_link(PAGES[key], label=label, icon=icon)
