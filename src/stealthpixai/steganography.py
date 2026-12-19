"""LSB image encoding and decoding."""

from __future__ import annotations

import struct
from io import BytesIO

from PIL import Image

from .crypto import NONCE_SIZE, SALT_SIZE, decrypt_message, encrypt_message

MAGIC = b"SPAI"
LENGTH_SIZE = 4
HEADER_SIZE = len(MAGIC) + SALT_SIZE + NONCE_SIZE + LENGTH_SIZE
TAG_SIZE = 16

# Lookup tables for fast bit work on raw channel bytes (no per-bit Python loop).
_LSB_TO_ASCII = bytes(0x30 | (value & 1) for value in range(256))  # 0x30 == "0"
_CLEAR_LSB = bytes(value & 0xFE for value in range(256))
_ASCII_TO_BIT = bytes.maketrans(b"01", b"\x00\x01")


class SteganographyError(ValueError):
    """Image is unsupported, too small, or contains no valid payload."""


def _check_format(image: Image.Image) -> None:
    if image.format == "JPEG":
        raise SteganographyError("JPEG is not supported. Use a PNG image.")


def _to_rgb(image: Image.Image) -> Image.Image:
    _check_format(image)
    return image.convert("RGB")


def _capacity(width: int, height: int) -> int:
    available = (width * height * 3) // 8
    return max(0, available - HEADER_SIZE - TAG_SIZE)


def max_message_bytes(image: Image.Image) -> int:
    """Maximum plaintext bytes that fit, excluding encryption/header overhead."""
    _check_format(image)
    return _capacity(image.width, image.height)


def _pack_lsbs(channel_values: bytes, byte_count: int) -> bytes:
    """Collect the least-significant bit of each channel value into bytes."""
    bit_count = byte_count * 8
    if len(channel_values) < bit_count:
        raise SteganographyError("Image does not contain a complete hidden message.")
    if byte_count == 0:
        return b""
    bits = bytes(channel_values[:bit_count]).translate(_LSB_TO_ASCII)
    return int(bits, 2).to_bytes(byte_count, "big")


def _embed_lsbs(channel_values: bytes, payload: bytes) -> bytes:
    """Return channel values whose first len(payload) * 8 LSBs carry the payload."""
    bit_count = len(payload) * 8
    if bit_count > len(channel_values):
        raise SteganographyError("Payload does not fit in this image.")
    if bit_count == 0:
        return bytes(channel_values)
    cleared = bytes(channel_values[:bit_count]).translate(_CLEAR_LSB)
    bits = bin(int.from_bytes(payload, "big"))[2:].zfill(bit_count)
    bit_values = bits.encode("ascii").translate(_ASCII_TO_BIT)
    # Every cleared value is even and every bit value is 0 or 1, so adding the
    # two big-endian integers sets each LSB without carrying into a neighbour.
    total = int.from_bytes(cleared, "big") + int.from_bytes(bit_values, "big")
    return total.to_bytes(bit_count, "big") + bytes(channel_values[bit_count:])


def encode_message(image: Image.Image, message: str, password: str) -> bytes:
    """Encrypt text, embed it in an image, and return PNG bytes."""
    if not message:
        raise SteganographyError("Message must not be empty.")
    rgb = _to_rgb(image)
    plain = message.encode("utf-8")
    capacity = _capacity(rgb.width, rgb.height)
    if len(plain) > capacity:
        raise SteganographyError(
            f"Message is too large for this image. Maximum: {capacity} bytes."
        )

    salt, nonce, ciphertext = encrypt_message(plain, password)
    payload = MAGIC + salt + nonce + struct.pack(">I", len(ciphertext)) + ciphertext
    pixels = _embed_lsbs(rgb.tobytes(), payload)

    encoded = Image.frombytes("RGB", rgb.size, pixels)
    output = BytesIO()
    encoded.save(output, format="PNG")
    return output.getvalue()


def _parse_header(values: bytes) -> tuple[bytes, bytes, int]:
    header = _pack_lsbs(values, HEADER_SIZE)
    if header[: len(MAGIC)] != MAGIC:
        raise SteganographyError("No StealthPixAI message was found in this image.")

    offset = len(MAGIC)
    salt = header[offset : offset + SALT_SIZE]
    offset += SALT_SIZE
    nonce = header[offset : offset + NONCE_SIZE]
    offset += NONCE_SIZE
    ciphertext_length = struct.unpack(">I", header[offset : offset + LENGTH_SIZE])[0]

    available_bytes = (len(values) // 8) - HEADER_SIZE
    if ciphertext_length < TAG_SIZE or ciphertext_length > available_bytes:
        raise SteganographyError("Hidden data length is invalid or image is damaged.")
    return salt, nonce, ciphertext_length


def detect_payload(image: Image.Image) -> int | None:
    """Return the size in bytes of an embedded StealthPixAI payload, or None.

    Only the public header is read: no password is needed and nothing is decrypted.
    The size includes the 36-byte header, the ciphertext, and its authentication tag.
    """
    rgb = _to_rgb(image)
    try:
        _salt, _nonce, ciphertext_length = _parse_header(rgb.tobytes())
    except SteganographyError:
        return None
    return HEADER_SIZE + ciphertext_length


def decode_message(image: Image.Image, password: str) -> str:
    """Extract, decrypt, and return the hidden UTF-8 message."""
    rgb = _to_rgb(image)
    values = rgb.tobytes()
    salt, nonce, ciphertext_length = _parse_header(values)

    ciphertext = _pack_lsbs(values[HEADER_SIZE * 8 :], ciphertext_length)
    plaintext = decrypt_message(salt, nonce, ciphertext, password)
    try:
        return plaintext.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SteganographyError("Decrypted data is not valid UTF-8 text.") from exc
