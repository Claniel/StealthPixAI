"""LSB steganography for lossless PNG images."""
from __future__ import annotations

from io import BytesIO

from PIL import Image

MAGIC = b"SPAI"
HEADER_SIZE = len(MAGIC) + 4


class SteganographyError(ValueError):
    """Raised when a carrier image cannot store or reveal a payload."""


def _bytes_to_bits(data: bytes):
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def _bits_to_bytes(bits):
    output = bytearray()
    value = 0
    count = 0
    for bit in bits:
        value = (value << 1) | int(bit)
        count += 1
        if count == 8:
            output.append(value)
            value = 0
            count = 0
    if count:
        raise SteganographyError("Hidden data is incomplete.")
    return bytes(output)


def capacity_bytes(image: Image.Image) -> int:
    """Return maximum payload bytes available, excluding the format header."""
    rgb = image.convert("RGB")
    return max(0, (rgb.width * rgb.height * 3) // 8 - HEADER_SIZE)


def encode_image(image: Image.Image, payload: bytes) -> bytes:
    """Embed bytes in RGB LSBs and return a PNG byte stream."""
    if not payload:
        raise SteganographyError("There is no data to hide.")

    rgb = image.convert("RGB")
    pixels = bytearray(rgb.tobytes())
    header = MAGIC + len(payload).to_bytes(4, "big")
    data = header + payload
    required_bits = len(data) * 8

    if required_bits > len(pixels):
        available = capacity_bytes(rgb)
        raise SteganographyError(
            f"Message is too large for this image. Available capacity: {available} bytes."
        )

    for index, bit in enumerate(_bytes_to_bits(data)):
        pixels[index] = (pixels[index] & 0xFE) | bit

    encoded = Image.frombytes("RGB", rgb.size, bytes(pixels))
    output = BytesIO()
    encoded.save(output, format="PNG", optimize=True)
    return output.getvalue()


def decode_image(image: Image.Image) -> bytes:
    """Extract the embedded payload from an image."""
    rgb = image.convert("RGB")
    pixels = rgb.tobytes()
    total_bits = len(pixels)

    def read_bytes(start_bit: int, count: int) -> bytes:
        end_bit = start_bit + count * 8
        if end_bit > total_bits:
            raise SteganographyError("No valid StealthPixAI message was found.")
        bits = (pixels[i] & 1 for i in range(start_bit, end_bit))
        return _bits_to_bytes(bits)

    header = read_bytes(0, HEADER_SIZE)
    if header[: len(MAGIC)] != MAGIC:
        raise SteganographyError("No StealthPixAI message was found in this image.")

    payload_length = int.from_bytes(header[len(MAGIC) :], "big")
    if payload_length <= 0 or (HEADER_SIZE + payload_length) * 8 > total_bits:
        raise SteganographyError("The hidden message appears to be damaged.")

    return read_bytes(HEADER_SIZE * 8, payload_length)
