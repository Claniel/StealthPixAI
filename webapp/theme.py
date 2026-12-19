"""Visual theme and small HTML building blocks for the web interface."""

from __future__ import annotations

from html import escape

import streamlit as st

BANNER = "\n".join(
    [
        "███████╗████████╗███████╗ █████╗ ██╗  ████████╗██╗  ██╗██████╗ ██╗██╗  ██╗<b> █████╗ ██╗</b>",
        "██╔════╝╚══██╔══╝██╔════╝██╔══██╗██║  ╚══██╔══╝██║  ██║██╔══██╗██║╚██╗██╔╝<b>██╔══██╗██║</b>",
        "███████╗   ██║   █████╗  ███████║██║     ██║   ███████║██████╔╝██║ ╚███╔╝ <b>███████║██║</b>",
        "╚════██║   ██║   ██╔══╝  ██╔══██║██║     ██║   ██╔══██║██╔═══╝ ██║ ██╔██╗ <b>██╔══██║██║</b>",
        "███████║   ██║   ███████╗██║  ██║███████╗██║   ██║  ██║██║     ██║██╔╝ ██╗<b>██║  ██║██║</b>",
        "╚══════╝   ╚═╝   ╚══════╝╚═╝  ╚═╝╚══════╝╚═╝   ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝<b>╚═╝  ╚═╝╚═╝</b>",
    ]
)

CSS = """
<style>
:root {
  --spx-bg: #040806;
  --spx-panel: #0a140e;
  --spx-panel-2: #06100a;
  --spx-line: #17402a;
  --spx-green: #00ff9c;
  --spx-green-dim: #00b36d;
  --spx-cyan: #22e4ff;
  --spx-red: #ff3d6e;
  --spx-amber: #ffc857;
  --spx-text: #d6ffe8;
  --spx-muted: #7fa892;
  --spx-glow: 0 0 18px rgba(0, 255, 156, .35);
  --spx-mono: "Source Code Pro", "JetBrains Mono", "Fira Code", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

/* ---------- canvas: grid, glow, scanlines ---------- */
.stApp {
  background:
    radial-gradient(1100px 520px at 8% -8%, rgba(0, 255, 156, .10), transparent 60%),
    radial-gradient(900px 480px at 105% 0%, rgba(34, 228, 255, .07), transparent 60%),
    linear-gradient(rgba(0, 255, 156, .035) 1px, transparent 1px) 0 0 / 100% 32px,
    linear-gradient(90deg, rgba(0, 255, 156, .035) 1px, transparent 1px) 0 0 / 32px 100%,
    var(--spx-bg);
}
.stApp::after {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 2;
  background: repeating-linear-gradient(to bottom, transparent 0 2px, rgba(0, 0, 0, .22) 3px);
  opacity: .45;
}
header[data-testid="stHeader"] {
  background: rgba(4, 8, 6, .82);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--spx-line);
}
.block-container { padding-top: 5.2rem; max-width: 1180px; }
::selection { background: var(--spx-green); color: #00140a; }

/* ---------- top menu ---------- */
header[data-testid="stHeader"] a,
header[data-testid="stHeader"] button { font-family: var(--spx-mono); letter-spacing: .04em; }
[data-testid="stTopNavLink"],
[data-testid="stTopNavSection"] {
  border-radius: 4px;
  text-transform: uppercase;
  font-size: .82rem;
}
[data-testid="stTopNavLink"]:hover { background: rgba(0, 255, 156, .08); }
[data-testid="stTopNavLink"][aria-current="page"] {
  background: rgba(0, 255, 156, .12);
  box-shadow: inset 0 -2px 0 var(--spx-green);
}

/* ---------- typography ---------- */
h1, h2, h3, h4 { letter-spacing: .02em; }
h1 { color: var(--spx-green); text-shadow: var(--spx-glow); }
h2, h3 { color: var(--spx-text); }
a { text-decoration: none; }
code { color: var(--spx-green); }

/* ---------- buttons ---------- */
[data-testid^="stBaseButton"] {
  font-family: var(--spx-mono);
  text-transform: uppercase;
  letter-spacing: .08em;
  font-size: .85rem;
  transition: box-shadow .15s ease, background .15s ease, color .15s ease;
}
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--spx-green);
  color: #00140a;
  border: 1px solid var(--spx-green);
  font-weight: 700;
  box-shadow: 0 0 14px rgba(0, 255, 156, .25);
}
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primary"]:focus-visible,
[data-testid="stBaseButton-primaryFormSubmit"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:focus-visible {
  background: #5cffc0;
  color: #00140a;
  border-color: #5cffc0;
  box-shadow: 0 0 26px rgba(0, 255, 156, .55);
}
[data-testid="stBaseButton-secondary"]:hover { border-color: var(--spx-green); color: var(--spx-green); }

/* ---------- inputs ---------- */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
  background: var(--spx-panel-2) !important;
}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within {
  box-shadow: 0 0 0 1px var(--spx-green), var(--spx-glow);
}
textarea, input { caret-color: var(--spx-green); }
[data-testid="stFileUploaderDropzone"] {
  background: repeating-linear-gradient(135deg, rgba(0, 255, 156, .03) 0 10px, transparent 10px 20px), var(--spx-panel-2);
  border: 1px dashed var(--spx-green-dim);
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--spx-green); box-shadow: var(--spx-glow); }

/* ---------- panels ---------- */
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stExpander"] details, [data-testid="stTabs"] {
  background: linear-gradient(180deg, rgba(10, 20, 14, .85), rgba(6, 16, 10, .85));
}
[data-testid="stMetric"] {
  border: 1px solid var(--spx-line);
  border-radius: 6px;
  padding: .6rem .8rem;
  background: var(--spx-panel-2);
}
[data-testid="stMetricValue"] { color: var(--spx-green); font-size: 1.35rem; }
[data-testid="stImage"] img { border: 1px solid var(--spx-line); border-radius: 4px; }

/* ---------- custom blocks ---------- */
.spx-hero { padding: .5rem 0 1.2rem; }
.spx-banner {
  margin: 0;
  font-family: var(--spx-mono);
  font-size: clamp(4px, 1.02vw, 12px);
  line-height: 1.05;
  color: var(--spx-green);
  text-shadow: 0 0 10px rgba(0, 255, 156, .55);
  white-space: pre;
  overflow: hidden;
}
.spx-banner b { color: var(--spx-cyan); font-weight: 400; text-shadow: 0 0 10px rgba(34, 228, 255, .55); }
.spx-tagline { margin-top: .9rem; font-size: 1.05rem; color: var(--spx-text); }
.spx-tagline .spx-prompt { color: var(--spx-green); }
.spx-cursor {
  display: inline-block; width: .6em; height: 1.1em; margin-left: .15em;
  vertical-align: -.15em; background: var(--spx-green);
  animation: spx-blink 1.05s steps(1) infinite;
}
@keyframes spx-blink { 50% { opacity: 0; } }

.spx-glitch { position: relative; display: inline-block; color: var(--spx-green); text-shadow: var(--spx-glow); }
.spx-glitch::before, .spx-glitch::after {
  content: attr(data-text); position: absolute; inset: 0; pointer-events: none; opacity: 0; text-shadow: none;
}
.spx-glitch::before { color: var(--spx-cyan); clip-path: inset(0 0 55% 0); animation: spx-glitch-a 4.2s steps(1) infinite; }
.spx-glitch::after { color: var(--spx-red); clip-path: inset(55% 0 0 0); animation: spx-glitch-b 4.2s steps(1) infinite; }
@keyframes spx-glitch-a {
  0%, 91%, 100% { opacity: 0; transform: none; }
  92% { opacity: .9; transform: translate(4px, -1px); }
  94% { opacity: .9; transform: translate(-3px, 0); }
  96% { opacity: 0; }
}
@keyframes spx-glitch-b {
  0%, 92%, 100% { opacity: 0; transform: none; }
  93% { opacity: .85; transform: translate(-4px, 1px); }
  95% { opacity: .85; transform: translate(3px, 0); }
  97% { opacity: 0; }
}

.spx-page-head { margin: 0 0 1.4rem; }
.spx-page-head .spx-kicker { color: var(--spx-muted); font-size: .8rem; letter-spacing: .25em; text-transform: uppercase; }
.spx-page-head h1 { margin: .15rem 0 .35rem; padding: 0; font-size: clamp(1.8rem, 4vw, 2.6rem); }
.spx-page-head p { margin: 0; color: var(--spx-muted); }

.spx-step { display: flex; align-items: center; gap: .6rem; margin: 1rem 0 .35rem; font-size: .8rem; letter-spacing: .2em; text-transform: uppercase; color: var(--spx-muted); }
.spx-step span { color: #00140a; background: var(--spx-green); padding: .05rem .4rem; border-radius: 3px; font-weight: 700; letter-spacing: .05em; }
.spx-step::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, var(--spx-line), transparent); }

.spx-chips { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1rem 0 .4rem; }
.spx-chip {
  border: 1px solid var(--spx-line); border-radius: 999px; padding: .18rem .7rem;
  font-size: .78rem; color: var(--spx-text); background: rgba(0, 255, 156, .05);
}
.spx-chip.ok { border-color: var(--spx-green-dim); color: var(--spx-green); }
.spx-chip.warn { border-color: #6b5420; color: var(--spx-amber); }
.spx-chip.bad { border-color: #6b2036; color: var(--spx-red); }
.spx-chip.info { border-color: #1b5260; color: var(--spx-cyan); }

.spx-term {
  border: 1px solid var(--spx-line); border-radius: 8px; overflow: hidden;
  background: #020503; box-shadow: 0 10px 40px rgba(0, 0, 0, .45), inset 0 0 30px rgba(0, 255, 156, .04);
  margin: .4rem 0 1rem;
}
.spx-term-bar {
  display: flex; align-items: center; gap: .4rem; padding: .45rem .75rem;
  border-bottom: 1px solid var(--spx-line); background: var(--spx-panel); font-size: .75rem; color: var(--spx-muted);
}
.spx-term-bar i { width: .62rem; height: .62rem; border-radius: 50%; background: #23352b; display: inline-block; }
.spx-term-bar i:nth-child(1) { background: #ff5f57; } .spx-term-bar i:nth-child(2) { background: #febc2e; } .spx-term-bar i:nth-child(3) { background: #28c840; }
.spx-term-bar em { margin-left: .5rem; font-style: normal; }
.spx-term pre {
  margin: 0; padding: .8rem 1rem; background: transparent; border: 0;
  font-family: var(--spx-mono); font-size: .82rem; line-height: 1.6; color: var(--spx-text);
  white-space: pre-wrap; word-break: break-word;
}
.spx-term .ok { color: var(--spx-green); } .spx-term .info { color: var(--spx-cyan); }
.spx-term .warn { color: var(--spx-amber); } .spx-term .bad { color: var(--spx-red); } .spx-term .dim { color: var(--spx-muted); }

.spx-meter { margin: .35rem 0 .9rem; }
.spx-meter-head { display: flex; justify-content: space-between; font-size: .78rem; color: var(--spx-muted); margin-bottom: .3rem; text-transform: uppercase; letter-spacing: .12em; }
.spx-meter-head b { color: var(--spx-text); font-weight: 500; letter-spacing: 0; text-transform: none; }
.spx-meter-track { height: 10px; border: 1px solid var(--spx-line); border-radius: 2px; background: var(--spx-panel-2); overflow: hidden; }
.spx-meter-fill {
  height: 100%; min-width: 3px; background: repeating-linear-gradient(90deg, var(--fill) 0 6px, transparent 6px 8px);
  box-shadow: 0 0 10px var(--fill);
}

.spx-card-title { font-size: 1.05rem; color: var(--spx-green); margin-bottom: .25rem; }
.spx-card-text { color: var(--spx-muted); font-size: .86rem; min-height: 3.2em; }

.spx-legal-box {
  border: 1px solid #6b5420; background: rgba(255, 200, 87, .05); border-radius: 8px;
  padding: .9rem 1.1rem; margin: .4rem 0 1rem; color: var(--spx-text); font-size: .9rem;
}
.spx-legal-box b { color: var(--spx-amber); }

.spx-footer { color: var(--spx-muted); font-size: .76rem; letter-spacing: .05em; }
.spx-footer b { color: var(--spx-green); font-weight: 500; }

@media (prefers-reduced-motion: reduce) {
  .spx-cursor, .spx-glitch::before, .spx-glitch::after { animation: none; }
}
@media (max-width: 640px) {
  .block-container { padding-top: 4.4rem; }
  .stApp::after { opacity: .25; }
}
</style>
"""


def apply_theme() -> None:
    st.html(CSS)


def page_header(kicker: str, title: str, subtitle: str) -> None:
    st.html(
        f"""<div class="spx-page-head">
  <div class="spx-kicker">// {escape(kicker)}</div>
  <h1><span class="spx-glitch" data-text="{escape(title)}">{escape(title)}</span></h1>
  <p>{escape(subtitle)}</p>
</div>"""
    )


def step(number: str, label: str) -> None:
    st.html(f'<div class="spx-step"><span>{escape(number)}</span>{escape(label)}</div>')


def chips(items: list[tuple[str, str]]) -> None:
    """Render small status pills. Each item is (text, kind) with kind in ok/warn/bad/info/''."""
    body = "".join(f'<span class="spx-chip {escape(kind)}">{escape(text)}</span>' for text, kind in items)
    st.html(f'<div class="spx-chips">{body}</div>')


def terminal(lines: list[tuple[str, str]], title: str = "stealthpix@local: ~") -> None:
    """Render a terminal window. Each line is (text, kind) with kind in ok/info/warn/bad/dim/''."""
    prefixes = {"ok": "[+]", "info": "[*]", "warn": "[!]", "bad": "[x]", "dim": "   ", "": "   "}
    rows = []
    for text, kind in lines:
        prefix = prefixes.get(kind, "   ")
        rows.append(f'<span class="{escape(kind)}">{prefix}</span> {escape(text)}')
    st.html(
        f"""<div class="spx-term" role="log">
  <div class="spx-term-bar"><i></i><i></i><i></i><em>{escape(title)}</em></div>
  <pre>{"<br>".join(rows)}</pre>
</div>"""
    )


def meter(label: str, value_text: str, fraction: float, color: str = "var(--spx-green)") -> None:
    pct = max(0.0, min(1.0, fraction)) * 100
    st.html(
        f"""<div class="spx-meter" role="meter" aria-label="{escape(label)}" aria-valuenow="{pct:.0f}" aria-valuemin="0" aria-valuemax="100">
  <div class="spx-meter-head"><span>{escape(label)}</span><b>{escape(value_text)}</b></div>
  <div class="spx-meter-track"><div class="spx-meter-fill" style="width:{pct:.1f}%; --fill:{color}"></div></div>
</div>"""
    )


def human_bytes(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:,.0f} {unit}" if unit == "B" else f"{value:,.2f} {unit}"
        value /= 1024
    return f"{size} B"
