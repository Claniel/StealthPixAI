"""Pages of the StealthPixAI web interface."""

from __future__ import annotations

import hashlib
import math
import time
from io import BytesIO
from pathlib import PurePath

import streamlit as st
from PIL import Image, UnidentifiedImageError

from stealthpixai import __version__, decode_message, detect_payload, encode_message, max_message_bytes
from stealthpixai.analysis import lsb_plane, password_strength, scan_image
from stealthpixai.crypto import DecryptionError
from stealthpixai.steganography import HEADER_SIZE, TAG_SIZE, SteganographyError

from . import legal, nav, theme
from .state import drop, wipe, wkey

MAX_PIXELS = 40_000_000  # about 8000 x 5000; keeps memory use predictable
Image.MAX_IMAGE_PIXELS = MAX_PIXELS
PREVIEW_SIZE = (900, 900)
STRENGTH_COLORS = ["var(--spx-line)", "var(--spx-red)", "var(--spx-amber)", "var(--spx-green)", "var(--spx-cyan)"]


# ---------------------------------------------------------------- helpers


def _load_png(upload) -> tuple[Image.Image, bytes] | None:
    if upload is None:
        return None
    data = upload.getvalue()
    try:
        image = Image.open(BytesIO(data))
        if image.format != "PNG":
            st.error("Only PNG images are supported.")
            return None
        if image.width * image.height > MAX_PIXELS:
            st.error(f"Image is too large ({image.width}x{image.height}). Limit: {MAX_PIXELS:,} pixels.")
            return None
        image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        st.error("This file is not a valid PNG image.")
        return None
    return image, data


def _preview(image: Image.Image) -> Image.Image:
    thumb = image.convert("RGB")
    thumb.thumbnail(PREVIEW_SIZE)
    return thumb


def _sha(data: bytes) -> str:
    digest = hashlib.sha256(data).hexdigest()
    return f"{digest[:12]}…{digest[-6:]}"


def _safe_name(upload) -> str:
    name = PurePath(upload.name).name if upload is not None else "image.png"
    return name[:80]


def _payload_bitmap(original: Image.Image, encoded_png: bytes, payload_bytes: int) -> Image.Image:
    """Grid of the channel values that carry the payload: bright = LSB flipped."""
    bits = min(payload_bytes * 8, 128 * 128)
    before = original.convert("RGB").tobytes()[:bits]
    after = Image.open(BytesIO(encoded_png)).convert("RGB").tobytes()[:bits]
    side = max(8, math.ceil(math.sqrt(bits)))
    cells = bytearray(side * side)
    for index in range(bits):
        cells[index] = 2 if before[index] != after[index] else 1
    grid = Image.frombytes("P", (side, side), bytes(cells))
    grid.putpalette([4, 8, 6, 15, 61, 38, 0, 255, 156] + [0, 0, 0] * 253)
    scale = max(1, 384 // side)
    return grid.resize((side * scale, side * scale), Image.Resampling.NEAREST).convert("RGB")


def _placeholder(lines: list[tuple[str, str]], title: str) -> None:
    theme.terminal(lines + [("_", "dim")], title=title)


# ---------------------------------------------------------------- home


def home() -> None:
    st.html(
        f"""<section class="spx-hero">
  <pre class="spx-banner" aria-label="StealthPixAI">{theme.BANNER}</pre>
  <div class="spx-tagline"><span class="spx-prompt">root@stealthpix:~$</span>
    encrypt &middot; embed &middot; extract<span class="spx-cursor"></span></div>
</section>"""
    )
    theme.chips(
        [
            ("AES-256-GCM", "ok"),
            ("scrypt KDF", "ok"),
            ("PNG · LSB", "info"),
            ("zero storage", "info"),
            ("no tracking", "info"),
            ("open source · MIT", ""),
            (f"v{__version__}", ""),
        ]
    )

    cards = [
        ("encode", ":material/enhanced_encryption:", "Encode", "Encrypt a message and hide it inside a PNG image."),
        ("decode", ":material/key:", "Decode", "Extract a hidden message and decrypt it with the password."),
        ("scan", ":material/radar:", "Scan", "Check an image for a hidden payload and view its bit-plane."),
    ]
    columns = st.columns(3, gap="medium")
    for column, (key, icon, title, text) in zip(columns, cards):
        with column, st.container(border=True):
            st.html(f'<div class="spx-card-title">&gt; {title.lower()}</div><div class="spx-card-text">{text}</div>')
            nav.link(key, f"Open {title}", icon=icon)

    st.html('<div class="spx-step"><span>//</span>How it works</div>')
    theme.terminal(
        [
            ("you type a message and choose a password", "info"),
            ("scrypt (N=2^14, r=8, p=1) + random 16-byte salt  ->  256-bit key", "ok"),
            ("AES-256-GCM + random 96-bit nonce  ->  ciphertext + 128-bit auth tag", "ok"),
            ("header + ciphertext written into the lowest bit of each R, G, B value", "ok"),
            ("output: a PNG that looks identical to the original", "ok"),
            ("reveal: read the bits back, verify the tag, decrypt", "info"),
        ],
        title="stealthpix@local: ~/pipeline",
    )

    st.html(
        """<div class="spx-legal-box"><b>[!] Lawful use only.</b>
StealthPixAI is an educational privacy tool. You must accept the rules of use before the tools unlock.
Encryption protects what a message says, not the fact that an image was changed.</div>"""
    )
    nav.link("rules", "Read the rules of use", icon=":material/gavel:")


# ---------------------------------------------------------------- encode


def encode() -> None:
    theme.page_header("encode", "Hide a message", "Encrypt text with a password and embed it in the pixels of a PNG image.")
    if not legal.require_acceptance():
        return

    result_key = "spx_enc_result"
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        theme.step("01", "Carrier image")
        upload = st.file_uploader(
            "Carrier PNG",
            type=["png"],
            key=wkey("enc_file"),
            on_change=drop,
            args=(result_key,),
            label_visibility="collapsed",
            help="Use an image you own or have permission to use. PNG only.",
        )
        loaded = _load_png(upload)

        theme.step("02", "Secret message")
        message = st.text_area(
            "Secret message",
            key=wkey("enc_msg"),
            height=170,
            placeholder="Type the message to hide…",
            label_visibility="collapsed",
            on_change=drop,
            args=(result_key,),
        )

        theme.step("03", "Encryption key")
        password = st.text_input(
            "Password", type="password", key=wkey("enc_pw"), placeholder="Password",
            on_change=drop, args=(result_key,), label_visibility="collapsed",
        )
        confirm = st.text_input(
            "Confirm password", type="password", key=wkey("enc_pw2"), placeholder="Repeat the password",
            on_change=drop, args=(result_key,), label_visibility="collapsed",
        )

    message_bytes = len(message.encode("utf-8"))
    strength = password_strength(password)
    with right:
        theme.step(">>", "Telemetry")
        if loaded:
            image, raw = loaded
            capacity = max_message_bytes(image)
            st.image(_preview(image), caption=f"{_safe_name(upload)} · {image.width}x{image.height} · {theme.human_bytes(len(raw))}")
            used = message_bytes / capacity if capacity else 1.0
            color = "var(--spx-red)" if message_bytes > capacity else "var(--spx-green)"
            theme.meter("Capacity", f"{message_bytes:,} / {capacity:,} B", used, color)
        else:
            _placeholder([("awaiting carrier image…", "dim")], "stealthpix@local: ~/encode")
        theme.meter(
            "Key strength",
            f"{strength.label} · ~{strength.bits:.0f} bits" if password else "no key",
            strength.score / 4,
            STRENGTH_COLORS[strength.score],
        )
        if password and confirm and password != confirm:
            st.html('<div class="spx-chips"><span class="spx-chip bad">passwords do not match</span></div>')

    if st.button("Encrypt & embed", type="primary", icon=":material/enhanced_encryption:", width="stretch"):
        problems = []
        if not loaded:
            problems.append("Upload a PNG carrier image.")
        if not message:
            problems.append("Write a message to hide.")
        if not password:
            problems.append("Enter a password.")
        elif password != confirm:
            problems.append("The two passwords do not match.")
        if loaded and message_bytes > max_message_bytes(loaded[0]):
            problems.append("The message is too large for this image. Use a bigger image or a shorter message.")
        if problems:
            for problem in problems:
                st.error(problem)
        else:
            assert loaded is not None
            image, raw = loaded
            started = time.perf_counter()
            try:
                output = encode_message(image, message, password)
            except (SteganographyError, ValueError, OSError) as exc:
                st.error(str(exc))
            else:
                elapsed = time.perf_counter() - started
                payload = HEADER_SIZE + message_bytes + TAG_SIZE
                capacity_bits = image.width * image.height * 3
                stem = PurePath(_safe_name(upload)).stem or "image"
                log = [
                    (f"carrier   {_safe_name(upload)}  {image.width}x{image.height}  mode {image.mode}", "info"),
                    (f"payload   {message_bytes:,} B utf-8  ->  {message_bytes + TAG_SIZE:,} B AES-256-GCM (incl. 16 B tag)", "info"),
                    ("key       scrypt(N=2^14, r=8, p=1), fresh 16 B salt  ->  256-bit key", "ok"),
                    ("nonce     fresh 96-bit random nonce", "ok"),
                    (f"embed     {payload:,} B  ->  {payload * 8:,} LSBs ({payload * 8 / capacity_bits:.4%} of the image)", "ok"),
                    (f"output    PNG {theme.human_bytes(len(output))}  sha256 {_sha(output)}", "ok"),
                    (f"done in {elapsed:.2f} s · nothing was stored", "ok"),
                ]
                if strength.score <= 1:
                    log.insert(2, ("weak password: anyone who guesses it can read the message", "warn"))
                st.session_state[result_key] = {
                    "png": output,
                    "name": f"{stem}-encoded.png",
                    "log": log,
                    "payload": payload,
                }

    result = st.session_state.get(result_key)
    if result and loaded:
        theme.terminal(result["log"], title="stealthpix@local: ~/encode")
        st.download_button(
            "Download encoded PNG",
            result["png"],
            file_name=result["name"],
            mime="image/png",
            type="primary",
            icon=":material/download:",
            on_click="ignore",
            width="stretch",
        )
        original, encoded_view, bitmap = st.columns(3, gap="medium")
        original.image(_preview(loaded[0]), caption="Original")
        encoded_view.image(_preview(Image.open(BytesIO(result["png"]))), caption="Encoded · looks identical")
        bitmap.image(
            _payload_bitmap(loaded[0], result["png"], result["payload"]),
            caption="Payload bit map · bright = lowest bit flipped",
        )
        st.caption("Share the file as-is. Converting it to JPEG, resizing, or editing it destroys the hidden data.")


# ---------------------------------------------------------------- decode


def decode() -> None:
    theme.page_header("decode", "Reveal a message", "Extract the hidden bytes from a PNG and decrypt them with the password.")
    if not legal.require_acceptance():
        return

    result_key = "spx_dec_result"
    left, right = st.columns([1, 1.15], gap="large")
    with left:
        theme.step("01", "Encoded image")
        upload = st.file_uploader(
            "Encoded PNG",
            type=["png"],
            key=wkey("dec_file"),
            on_change=drop,
            args=(result_key,),
            label_visibility="collapsed",
        )
        loaded = _load_png(upload)
        payload = None
        if loaded:
            payload = detect_payload(loaded[0])
            st.image(_preview(loaded[0]), caption=f"{_safe_name(upload)} · {loaded[0].width}x{loaded[0].height}")
            if payload:
                theme.chips([("signature found", "ok"), (f"{payload:,} B embedded", "info")])
            else:
                theme.chips([("no StealthPixAI signature", "warn")])

        theme.step("02", "Decryption key")
        password = st.text_input(
            "Password", type="password", key=wkey("dec_pw"), placeholder="Password",
            on_change=drop, args=(result_key,), label_visibility="collapsed",
        )
        clicked = st.button("Decrypt & extract", type="primary", icon=":material/key:", width="stretch")

    if clicked:
        if not loaded:
            st.session_state[result_key] = {"ok": False, "log": [("no image loaded", "bad")]}
        elif not password:
            st.session_state[result_key] = {"ok": False, "log": [("enter the password", "bad")]}
        else:
            started = time.perf_counter()
            try:
                message = decode_message(loaded[0], password)
            except DecryptionError:
                st.session_state[result_key] = {
                    "ok": False,
                    "log": [
                        ("signature ok, header parsed", "ok"),
                        ("authentication failed: wrong password or modified image", "bad"),
                    ],
                }
            except (SteganographyError, ValueError, OSError) as exc:
                st.session_state[result_key] = {"ok": False, "log": [(str(exc), "bad")]}
            else:
                elapsed = time.perf_counter() - started
                st.session_state[result_key] = {
                    "ok": True,
                    "message": message,
                    "log": [
                        ("signature ok, header parsed", "ok"),
                        (f"read {payload or 0:,} B from the lowest bits", "ok"),
                        ("scrypt key derived, AES-GCM tag verified", "ok"),
                        (f"recovered {len(message.encode('utf-8')):,} B of text in {elapsed:.2f} s", "ok"),
                    ],
                }

    with right:
        theme.step(">>", "Output")
        result = st.session_state.get(result_key)
        if not result:
            _placeholder([("awaiting image and key…", "dim")], "stealthpix@local: ~/decode")
            return
        theme.terminal(result["log"], title="stealthpix@local: ~/decode")
        if result["ok"]:
            st.code(result["message"], language=None, wrap_lines=True)
            st.download_button(
                "Save as .txt",
                result["message"].encode("utf-8"),
                file_name="message.txt",
                mime="text/plain",
                icon=":material/description:",
                on_click="ignore",
            )


# ---------------------------------------------------------------- scan


def scan() -> None:
    theme.page_header(
        "scan", "Inspect an image", "Look for a StealthPixAI signature and visualise the lowest bits. No password needed."
    )
    if not legal.require_acceptance():
        return

    upload = st.file_uploader("Image to scan", type=["png"], key=wkey("scan_file"), label_visibility="collapsed")
    loaded = _load_png(upload)
    if not loaded:
        _placeholder([("drop a PNG to start the scan…", "dim")], "stealthpix@local: ~/scan")
        return

    image, raw = loaded
    report = scan_image(image)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Resolution", f"{report.width}x{report.height}")
    m2.metric("Pixels", f"{report.pixels:,}")
    m3.metric("Capacity", theme.human_bytes(report.capacity_bytes))
    m4.metric("Signature", "FOUND" if report.has_payload else "none")

    red, green, blue = report.lsb_ones_ratio
    lines = [
        (f"file      {_safe_name(upload)}  {theme.human_bytes(len(raw))}  sha256 {_sha(raw)}", "info"),
        (f"format    {report.image_format}  mode {report.mode}", "info"),
        (f"lsb ones  R {red:.3f}   G {green:.3f}   B {blue:.3f}", "info"),
    ]
    if report.has_payload:
        lines.append((f"StealthPixAI signature found · {report.payload_bytes:,} B embedded · open Decode with the password", "ok"))
    else:
        lines.append(("no StealthPixAI signature in the first bits", "warn"))
    theme.terminal(lines, title="stealthpix@local: ~/scan")

    meters = st.columns(3)
    for column, (name, ratio, color) in zip(
        meters,
        [("Red LSB ones", red, "var(--spx-red)"), ("Green LSB ones", green, "var(--spx-green)"), ("Blue LSB ones", blue, "var(--spx-cyan)")],
    ):
        with column:
            theme.meter(name, f"{ratio:.1%}", ratio, color)

    plane = lsb_plane(image)
    original_col, plane_col = st.columns(2, gap="medium")
    original_col.image(_preview(image), caption="Original")
    preview = plane.copy()
    preview.thumbnail(PREVIEW_SIZE, Image.Resampling.NEAREST)
    plane_col.image(preview, caption="Bit-plane 0 · each channel shows only its lowest bit")

    zoom = plane.crop((0, 0, min(plane.width, 96), min(plane.height, 48)))
    zoom = zoom.resize((zoom.width * 8, zoom.height * 8), Image.Resampling.NEAREST)
    st.image(zoom, caption="Zoom: top-left corner, where a payload starts (8x)")

    with st.expander("How to read this"):
        st.markdown(
            """
- **Signature** is the 4-byte `SPAI` marker that StealthPixAI writes first. It is not encrypted, so anyone can see that
  an image carries a StealthPixAI payload. Only the content is protected.
- **Bit-plane 0** shows the lowest bit of every colour value. Embedded ciphertext looks like random noise, which often
  stands out in the top rows of smooth images.
- **LSB ones** close to 50% is normal for photos *and* for encrypted data, so the ratio alone proves nothing.
- These views are educational. Real steganalysis uses statistical tests and is much more sensitive.
"""
        )


# ---------------------------------------------------------------- manual


def manual() -> None:
    theme.page_header("manual", "Field manual", "How StealthPixAI works, what it can do, and what it cannot.")
    tab_use, tab_tech, tab_cli, tab_faq = st.tabs(["Quick start", "Technical", "Command line", "FAQ"])
    with tab_use:
        st.markdown(
            """
#### Hide a message
1. Open **Encode** and accept the rules of use.
2. Upload a PNG image you own or may use. Bigger images hold longer messages.
3. Type the message, choose a strong password, and repeat it.
4. Press **Encrypt & embed** and download the encoded PNG.
5. Share the password with the recipient over a different channel than the image.

#### Reveal a message
1. Open **Decode** and upload the encoded PNG.
2. Enter the password and press **Decrypt & extract**.
3. Copy the text or save it as a `.txt` file.

#### Keep the hidden data alive
- Send the PNG **as a file** (e-mail attachment, file transfer, archive).
- Most chat apps and social networks recompress images and **destroy** the hidden bits.
- Never convert to JPEG, resize, crop, or edit the encoded image.
"""
        )
    with tab_tech:
        st.markdown(
            """
#### Pipeline
1. A fresh random **16-byte salt** and **12-byte nonce** are generated.
2. **scrypt** (N = 2^14, r = 8, p = 1) turns the password and salt into a 256-bit key.
3. **AES-256-GCM** encrypts the UTF-8 text and adds a 128-bit authentication tag.
4. The payload is written bit by bit into the lowest bit of each R, G and B value, row by row from the top-left pixel.
5. On reveal the header is read back, the length is checked, and AES-GCM verifies the tag before any text is shown.
   A wrong password or a single flipped bit is detected.

#### Payload layout
| Offset | Size | Field |
| --- | --- | --- |
| 0 | 4 B | Magic `SPAI` |
| 4 | 16 B | scrypt salt |
| 20 | 12 B | AES-GCM nonce |
| 32 | 4 B | Ciphertext length (big-endian) |
| 36 | n + 16 B | Ciphertext + authentication tag |

#### Capacity
`capacity = width x height x 3 / 8 - 52` bytes of UTF-8 text. A 1920x1080 image holds about 760 KB.

#### Limits
- **Not undetectable.** LSB embedding can be detected by steganalysis; the `SPAI` marker is visible to anyone.
- **PNG only.** Lossy formats destroy the payload.
- **No audit.** The code uses well-reviewed primitives from the `cryptography` package but has not been independently audited.
"""
        )
    with tab_cli:
        st.markdown(
            """
The command-line tool asks for the password interactively, so it never ends up in your shell history.

```bash
pip install -e .
stealthpixai hide   --image carrier.png --message-file secret.txt --output encoded.png
stealthpixai reveal --image encoded.png
stealthpixai reveal --image encoded.png --output recovered.txt
stealthpixai scan   --image encoded.png
```
"""
        )
    with tab_faq:
        st.markdown(
            """
**Is my data uploaded anywhere?**
Only to the StealthPixAI server you are using, and only into memory for your session. Nothing is written to disk,
logged, or sent to third parties. Running it on your own computer keeps everything local.

**I forgot the password. Can you recover the message?**
No. There is no backdoor and no reset. The message is lost.

**Why does decoding fail after I sent the image through a chat app?**
The app recompressed the image. Send it as a file instead.

**Is there AI in StealthPixAI?**
No model processes your data. Encryption and embedding are deterministic, standard algorithms.

**Can I use it at work or school?**
Only if your organisation's rules allow it. Bypassing security or monitoring rules is not allowed.
"""
        )


# ---------------------------------------------------------------- rules


def rules() -> None:
    theme.page_header("rules", "Rules of use", "Terms of Use and Privacy Notice. Plain language, no tracking.")
    if legal.accepted():
        theme.chips([("rules accepted for this session", "ok"), (f"version {legal.TERMS_VERSION}", "")])
        if st.button("Withdraw acceptance", icon=":material/block:"):
            legal.revoke()
            st.rerun()
    else:
        theme.chips([("rules not accepted yet", "warn"), (f"version {legal.TERMS_VERSION}", "")])

    tab_summary, tab_terms, tab_privacy = st.tabs(["Summary", "Terms of Use", "Privacy Notice"])
    with tab_summary:
        theme.terminal(legal.RULES_SUMMARY, title="stealthpix@local: ~/rules")
        if not legal.accepted():
            legal.acceptance_form()
    with tab_terms:
        st.markdown(legal.read_document(legal.TERMS_PATH))
    with tab_privacy:
        st.markdown(legal.read_document(legal.PRIVACY_PATH))


# ---------------------------------------------------------------- footer


def footer() -> None:
    if st.session_state.pop("spx_wiped", False):
        st.toast("Session wiped. Inputs and results were cleared.", icon=":material/delete_forever:")
    st.divider()
    left, middle, right = st.columns([3, 1.3, 1], vertical_alignment="center")
    with left:
        st.html(
            f'<div class="spx-footer"><b>StealthPixAI</b> v{__version__} · MIT License · '
            "educational &amp; lawful use only · nothing is stored</div>"
        )
    with middle:
        nav.link("rules", "Terms & Privacy", icon=":material/gavel:")
    with right:
        st.button("Wipe session", icon=":material/delete_forever:", on_click=wipe, width="stretch")
