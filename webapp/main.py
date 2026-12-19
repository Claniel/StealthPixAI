"""Page setup and top menu for the StealthPixAI web interface."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from . import nav, theme, views

ASSETS = Path(__file__).resolve().parent.parent / "assets"

MENU = [
    ("home", views.home, "Home", ":material/terminal:"),
    ("encode", views.encode, "Encode", ":material/enhanced_encryption:"),
    ("decode", views.decode, "Decode", ":material/key:"),
    ("scan", views.scan, "Scan", ":material/radar:"),
    ("manual", views.manual, "Manual", ":material/menu_book:"),
    ("rules", views.rules, "Rules", ":material/gavel:"),
]


def run(default: str = "home") -> None:
    st.set_page_config(
        page_title="StealthPixAI",
        page_icon=str(ASSETS / "icon.svg"),
        layout="wide",
        initial_sidebar_state="collapsed",
        menu_items={"About": "StealthPixAI: encrypted image steganography. Educational and lawful use only."},
    )
    st.logo(str(ASSETS / "logo.svg"), size="large", icon_image=str(ASSETS / "icon.svg"))
    theme.apply_theme()

    pages = [
        nav.register(key, st.Page(view, title=title, icon=icon, url_path=key, default=key == default))
        for key, view, title, icon in MENU
    ]
    st.navigation(pages, position="top").run()
    views.footer()
