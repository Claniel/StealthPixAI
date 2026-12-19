from io import BytesIO

import pytest
from PIL import Image

from stealthpixai import decode_message, encode_message, max_message_bytes
from stealthpixai.steganography import SteganographyError


def carrier():
    return Image.new("RGB", (256, 256), (120, 80, 200))


def test_image_round_trip():
    original = carrier()
    encoded = encode_message(original, "Hello, world! — café ✓ 🔐", "test-password")
    decoded_image = Image.open(BytesIO(encoded))
    assert decoded_image.format == "PNG"
    assert decode_message(decoded_image, "test-password") == "Hello, world! — café ✓ 🔐"


def test_wrong_password_rejected():
    encoded = encode_message(carrier(), "hidden", "right-password")
    with pytest.raises(ValueError):
        decode_message(Image.open(BytesIO(encoded)), "wrong-password")


def test_too_large_message_rejected():
    image = Image.new("RGB", (8, 8))
    assert max_message_bytes(image) == 0
    with pytest.raises(SteganographyError):
        encode_message(image, "This will not fit", "password")


def test_missing_payload_rejected():
    with pytest.raises(SteganographyError):
        decode_message(carrier(), "password")


def test_rgba_carrier_round_trip():
    original = Image.new("RGBA", (256, 256), (30, 80, 120, 90))
    encoded = encode_message(original, "alpha channel carrier", "test-password")
    assert decode_message(Image.open(BytesIO(encoded)), "test-password") == "alpha channel carrier"


def test_jpeg_carrier_is_rejected():
    jpeg_buffer = BytesIO()
    Image.new("RGB", (256, 256)).save(jpeg_buffer, format="JPEG")
    jpeg_buffer.seek(0)
    jpeg = Image.open(jpeg_buffer)
    with pytest.raises(SteganographyError, match="JPEG"):
        max_message_bytes(jpeg)


def test_tampered_payload_is_rejected():
    encoded = encode_message(carrier(), "integrity matters", "test-password")
    image = Image.open(BytesIO(encoded)).convert("RGB")
    pixels = bytearray(image.tobytes())
    # Flip a payload bit after the 36-byte StealthPixAI header.
    payload_start_bit = 36 * 8
    pixels[payload_start_bit] ^= 1
    damaged = Image.frombytes("RGB", image.size, bytes(pixels))
    with pytest.raises(ValueError):
        decode_message(damaged, "test-password")


def test_empty_message_rejected():
    with pytest.raises(SteganographyError, match="empty"):
        encode_message(carrier(), "", "test-password")


def test_corrupt_header_length_rejected():
    encoded = encode_message(carrier(), "check the header", "test-password")
    image = Image.open(BytesIO(encoded)).convert("RGB")
    pixels = bytearray(image.tobytes())
    # Corrupt the 4-byte ciphertext length field (header bytes 32..35).
    for index in range(32 * 8, 36 * 8):
        pixels[index] = (pixels[index] & 0xFE) | 1
    damaged = Image.frombytes("RGB", image.size, bytes(pixels))
    with pytest.raises(SteganographyError, match="length"):
        decode_message(damaged, "test-password")


def test_exact_capacity_round_trip():
    image = Image.new("RGB", (32, 32), (10, 20, 30))
    capacity = max_message_bytes(image)
    assert capacity > 0
    message = "x" * capacity
    encoded = encode_message(image, message, "test-password")
    assert decode_message(Image.open(BytesIO(encoded)), "test-password") == message


def test_detect_payload_reports_embedded_size():
    from stealthpixai import detect_payload
    from stealthpixai.steganography import HEADER_SIZE, TAG_SIZE

    assert detect_payload(carrier()) is None
    encoded = encode_message(carrier(), "abc", "test-password")
    assert detect_payload(Image.open(BytesIO(encoded))) == HEADER_SIZE + 3 + TAG_SIZE


def test_only_payload_lsbs_change():
    original = Image.new("RGB", (64, 64), (201, 100, 51))
    encoded = Image.open(BytesIO(encode_message(original, "lsb", "test-password")))
    before = original.tobytes()
    after = encoded.convert("RGB").tobytes()
    assert all(abs(a - b) <= 1 for a, b in zip(before, after))
    payload_bits = (36 + 3 + 16) * 8
    assert before[payload_bits:] == after[payload_bits:]


def test_large_image_round_trip_is_fast():
    import time

    image = Image.new("RGB", (1200, 1200), (12, 34, 56))
    message = "z" * 200_000
    started = time.perf_counter()
    encoded = encode_message(image, message, "test-password")
    assert decode_message(Image.open(BytesIO(encoded)), "test-password") == message
    assert time.perf_counter() - started < 10
