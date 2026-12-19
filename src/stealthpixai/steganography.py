"""LSB image encoding and decoding."""

import struct
from io import BytesIO

from PIL import Image

from .crypto import NONCE_SIZE, SALT_SIZE, decrypt_message, encrypt_message

MAGIC = b"SPAI"
LENGTH_SIZE = 4
HEADER_SIZE = len(MAGIC) + SALT_SIZE + NONCE_SIZE + LENGTH_SIZE
TAG_SIZE = 16


class SteganographyError(ValueError):
    """Image is unsupported, too small, or contains no valid payload."""


def _to_rgb(image: Image.Image) -> Image.Image:
    if image.format == "JPEG":
        raise SteganographyError("JPEG is not supported. Use a PNG image.")
    return image.convert("RGB")


def max_message_bytes(image: Image.Image) -> int:
    """Maximum plaintext bytes that fit, excluding encryption/header overhead."""
    rgb = _to_rgb(image)
    available = (rgb.width * rgb.height * 3) // 8
    return max(0, available - HEADER_SIZE - TAG_SIZE)


def _iter_bits(data: bytes):
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def _read_bytes(channel_values, byte_count: int) -> bytes:
    bit_count = byte_count * 8
    if len(channel_values) < bit_count:
        raise SteganographyError("Image does not contain a complete hidden message.")
    output = bytearray(byte_count)
    for index in range(bit_count):
        output[index // 8] |= (int(channel_values[index]) & 1) << (7 - index % 8)
    return bytes(output)


def encode_message(image: Image.Image, message: str, password: str) -> bytes:
    """Encrypt text, embed it in an image, and return PNG bytes."""
    if not message:
        raise SteganographyError("Message must not be empty.")
    rgb = _to_rgb(image)
    plain = message.encode("utf-8")
    capacity = max_message_bytes(rgb)
    if len(plain) > capacity:
        raise SteganographyError(
            f"Message is too large for this image. Maximum: {capacity} bytes."
        )

    salt, nonce, ciphertext = encrypt_message(plain, password)
    payload = MAGIC + salt + nonce + struct.pack(">I", len(ciphertext)) + ciphertext
    pixels = bytearray(rgb.tobytes())
    for index, bit in enumerate(_iter_bits(payload)):
        pixels[index] = (pixels[index] & 0xFE) | bit

    encoded = Image.frombytes("RGB", rgb.size, bytes(pixels))
    output = BytesIO()
    encoded.save(output, format="PNG")
    return output.getvalue()


def decode_message(image: Image.Image, password: str) -> str:
    """Extract, decrypt, and return the hidden UTF-8 message."""
    rgb = _to_rgb(image)
    values = rgb.tobytes()
    header = _read_bytes(values, HEADER_SIZE)
    if header[:len(MAGIC)] != MAGIC:
        raise SteganographyError("No StealthPixAI message was found in this image.")

    offset = len(MAGIC)
    salt = header[offset:offset + SALT_SIZE]
    offset += SALT_SIZE
    nonce = header[offset:offset + NONCE_SIZE]
    offset += NONCE_SIZE
    ciphertext_length = struct.unpack(">I", header[offset:offset + LENGTH_SIZE])[0]

    available_bytes = (len(values) // 8) - HEADER_SIZE
    if ciphertext_length < TAG_SIZE or ciphertext_length > available_bytes:
        raise SteganographyError("Hidden data length is invalid or image is damaged.")

    ciphertext = _read_bytes(values[HEADER_SIZE * 8:], ciphertext_length)
    plaintext = decrypt_message(salt, nonce, ciphertext, password)
    try:
        return plaintext.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SteganographyError("Decrypted data is not valid UTF-8 text.") from exc
