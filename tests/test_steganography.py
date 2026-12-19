from io import BytesIO

import pytest
from PIL import Image

from steganography import (
    SteganographyError,
    capacity_bytes,
    decode_image,
    encode_image,
)


def test_encode_decode_round_trip():
    image = Image.new("RGB", (200, 200), color=(120, 80, 200))
    payload = b"encrypted test payload"
    encoded = encode_image(image, payload)
    restored = Image.open(BytesIO(encoded))
    assert decode_image(restored) == payload


def test_capacity_is_positive_for_large_image():
    assert capacity_bytes(Image.new("RGB", (100, 100))) > 0


def test_payload_too_large_is_rejected():
    image = Image.new("RGB", (10, 10))
    with pytest.raises(SteganographyError):
        encode_image(image, b"x" * 100)
