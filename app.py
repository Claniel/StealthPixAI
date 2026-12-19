"""Streamlit user interface for StealthPixAI."""

from io import BytesIO

import streamlit as st
from PIL import Image, UnidentifiedImageError

from stealthpixai import decode_message, encode_message, max_message_bytes
from stealthpixai.crypto import DecryptionError
from stealthpixai.steganography import SteganographyError

st.set_page_config(page_title="StealthPixAI", page_icon="🕵️", layout="centered")
st.title("🕵️ StealthPixAI")
st.caption("Hide encrypted messages inside PNG images.")
st.markdown("Created by [Claniel](https://github.com/Claniel)")
st.info(
    "Use PNG files. JPEG compression and image edits can destroy hidden data. "
    "LSB steganography is not guaranteed to be undetectable."
)

tab_hide, tab_reveal = st.tabs(["🔒 Hide a message", "🔓 Reveal a message"])

with tab_hide:
    carrier = st.file_uploader("Choose a carrier PNG", type=["png"], key="carrier")
    message = st.text_area("Secret message", placeholder="Write the message to hide…")
    password = st.text_input("Encryption password", type="password", key="hide_password")

    if carrier:
        try:
            image = Image.open(BytesIO(carrier.getvalue()))
            capacity = max_message_bytes(image)
            st.caption(f"Approximate maximum message size: {capacity:,} UTF-8 bytes")
            if st.button("Encrypt and hide", type="primary"):
                if not password:
                    st.error("Enter a password.")
                elif not message:
                    st.error("Enter a message.")
                else:
                    result = encode_message(image, message, password)
                    st.success("Message encrypted and embedded.")
                    st.download_button(
                        "Download PNG",
                        result,
                        "stealthpixai_hidden.png",
                        "image/png",
                    )
        except (UnidentifiedImageError, OSError, SteganographyError) as exc:
            st.error(str(exc))

with tab_reveal:
    hidden_file = st.file_uploader(
        "Choose a PNG with a hidden message", type=["png"], key="hidden"
    )
    reveal_password = st.text_input(
        "Decryption password", type="password", key="reveal_password"
    )
    if hidden_file and st.button("Extract message", type="primary"):
        if not reveal_password:
            st.error("Enter the password.")
        else:
            try:
                hidden_image = Image.open(BytesIO(hidden_file.getvalue()))
                recovered = decode_message(hidden_image, reveal_password)
                st.success("Message decrypted successfully.")
                st.text_area("Recovered message", recovered, height=180)
            except (
                UnidentifiedImageError,
                OSError,
                SteganographyError,
                DecryptionError,
            ) as exc:
                st.error(str(exc))

st.divider()
st.caption(
    "Educational project. Do not rely on this tool as a guarantee of anonymity "
    "or undetectability."
)
