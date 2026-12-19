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
    image = Image.new("RGB", (16, 16))
    assert max_message_bytes(image) == 0
    with pytest.raises(SteganographyError):
        encode_message(image, "This will not fit", "password")


def test_missing_payload_rejected():
    with pytest.raises(SteganographyError):
        decode_message(carrier(), "password")
