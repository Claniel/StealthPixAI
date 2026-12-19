from io import BytesIO

from PIL import Image

from stealthpixai import encode_message
from stealthpixai.analysis import lsb_plane, password_strength, scan_image


def test_scan_clean_image():
    report = scan_image(Image.new("RGB", (100, 50), (2, 3, 4)))
    assert (report.width, report.height, report.pixels) == (100, 50, 5000)
    assert not report.has_payload
    assert report.lsb_ones_ratio == (0.0, 1.0, 0.0)
    assert report.capacity_bytes > 0


def test_scan_finds_signature():
    encoded = encode_message(Image.new("RGB", (100, 100)), "signal", "test-password")
    report = scan_image(Image.open(BytesIO(encoded)))
    assert report.has_payload
    assert report.image_format == "PNG"


def test_lsb_plane_is_black_and_white():
    plane = lsb_plane(Image.new("RGB", (4, 4), (1, 2, 255)))
    assert plane.getpixel((0, 0)) == (255, 0, 255)


def test_password_strength_ordering():
    assert password_strength("").score == 0
    assert password_strength("abc").score == 1
    assert password_strength("aaaaaaaaaaaaaaaaaaaa").score < password_strength("t7#Kp!2qZ9@x").score
    assert password_strength("correct horse battery staple 42").score == 4
