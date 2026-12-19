"""Streamlit user interface for StealthPixAI."""
from io import BytesIO

import streamlit as st
from PIL import Image, UnidentifiedImageError

from crypto_utils import DecryptionError, decrypt_message, encrypt_message
from steganography import (
    SteganographyError,
    capacity_bytes,
    decode_image,
    encode_image,
)

st.set_page_config(page_title="StealthPixAI", page_icon="🕵️", layout="centered")

st.title("🕵️ StealthPixAI")
st.caption("Hide encrypted messages inside PNG images.")

with st.sidebar:
    st.header("About")
    st.write(
        "StealthPixAI encrypts your text with AES-GCM before embedding it "
        "in the least-significant bits of a PNG image."
    )
    st.warning(
        "Use PNG files. JPEG compression and image-editing services can destroy "
        "the hidden data. Steganography is not a guarantee of anonymity."
    )

hide_tab, reveal_tab = st.tabs(["🔒 Hide a message", "🔓 Reveal a message"])

with hide_tab:
    st.subheader("Create a stego image")
    cover_file = st.file_uploader(
        "Choose a cover image", type=["png", "bmp"], key="cover"
    )
    message = st.text_area("Secret message", height=140, placeholder="Write your message…")
    password = st.text_input("Encryption password", type="password", key="hide_password")
    confirm_password = st.text_input(
        "Confirm password", type="password", key="confirm_password"
    )

    if cover_file is not None:
        try:
            cover = Image.open(cover_file)
            st.image(cover, caption=f"{cover.width} × {cover.height}", use_container_width=True)
            st.caption(f"Approximate maximum encrypted payload: {capacity_bytes(cover):,} bytes.")
        except (UnidentifiedImageError, OSError):
            st.error("This image could not be opened.")

    if st.button("Encrypt and hide message", type="primary", use_container_width=True):
        if cover_file is None:
            st.error("Choose a cover image first.")
        elif not message.strip():
            st.error("Enter a message to hide.")
        elif not password:
            st.error("Enter an encryption password.")
        elif password != confirm_password:
            st.error("The passwords do not match.")
        else:
            try:
                cover_file.seek(0)
                cover = Image.open(cover_file)
                encrypted = encrypt_message(message, password)
                result = encode_image(cover, encrypted)
                st.success("Your encrypted message is hidden in the PNG.")
                st.download_button(
                    "Download stego image",
                    data=result,
                    file_name="stealthpixai_image.png",
                    mime="image/png",
                    use_container_width=True,
                )
            except (SteganographyError, ValueError, OSError) as exc:
                st.error(str(exc))

with reveal_tab:
    st.subheader("Extract a hidden message")
    stego_file = st.file_uploader(
        "Choose a StealthPixAI PNG", type=["png", "bmp"], key="stego"
    )
    reveal_password = st.text_input("Decryption password", type="password", key="reveal_password")

    if st.button("Extract and decrypt", use_container_width=True):
        if stego_file is None:
            st.error("Choose an image first.")
        elif not reveal_password:
            st.error("Enter the password.")
        else:
            try:
                image = Image.open(stego_file)
                payload = decode_image(image)
                plaintext = decrypt_message(payload, reveal_password)
                st.success("Message successfully decrypted.")
                st.text_area("Recovered message", value=plaintext, height=180)
            except (SteganographyError, DecryptionError, UnidentifiedImageError, OSError) as exc:
                st.error(str(exc))
