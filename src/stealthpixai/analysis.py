"""Read-only helpers for inspecting carrier images and passwords."""

from __future__ import annotations

import math
import string
from dataclasses import dataclass

from PIL import Image

from .steganography import detect_payload, max_message_bytes

_LSB_TO_WHITE = [255 if value & 1 else 0 for value in range(256)]
_LSB_TO_ONE = [value & 1 for value in range(256)]


@dataclass(frozen=True)
class ScanReport:
    """What can be learned about an image without a password."""

    width: int
    height: int
    mode: str
    image_format: str | None
    capacity_bytes: int
    payload_bytes: int | None
    lsb_ones_ratio: tuple[float, float, float]

    @property
    def has_payload(self) -> bool:
        return self.payload_bytes is not None

    @property
    def pixels(self) -> int:
        return self.width * self.height


def scan_image(image: Image.Image) -> ScanReport:
    """Inspect an image for a StealthPixAI signature and LSB statistics."""
    capacity = max_message_bytes(image)
    payload = detect_payload(image)
    rgb = image.convert("RGB")
    ratios = []
    total = rgb.width * rgb.height or 1
    for channel in rgb.split():
        ones = channel.point(_LSB_TO_ONE).histogram()[1]
        ratios.append(ones / total)
    return ScanReport(
        width=image.width,
        height=image.height,
        mode=image.mode,
        image_format=image.format,
        capacity_bytes=capacity,
        payload_bytes=payload,
        lsb_ones_ratio=(ratios[0], ratios[1], ratios[2]),
    )


def lsb_plane(image: Image.Image) -> Image.Image:
    """Return an RGB image where every channel shows only its least-significant bit."""
    return image.convert("RGB").point(_LSB_TO_WHITE * 3)


@dataclass(frozen=True)
class PasswordStrength:
    score: int  # 0 (empty) .. 4 (very strong)
    label: str
    bits: float


_LABELS = ("none", "weak", "fair", "strong", "very strong")


def password_strength(password: str) -> PasswordStrength:
    """Rough brute-force estimate from length and character variety.

    This is a guide for the user interface, not a guarantee: dictionary words,
    names, and reused passwords are much weaker than this estimate suggests.
    """
    if not password:
        return PasswordStrength(0, _LABELS[0], 0.0)
    pool = 0
    if any(ch in string.ascii_lowercase for ch in password):
        pool += 26
    if any(ch in string.ascii_uppercase for ch in password):
        pool += 26
    if any(ch in string.digits for ch in password):
        pool += 10
    if any(ch in string.punctuation or ch == " " for ch in password):
        pool += 33
    if any(ord(ch) > 127 for ch in password):
        pool += 100
    unique = len(set(password))
    effective_length = min(len(password), unique * 2)
    bits = effective_length * math.log2(max(pool, 2))
    if bits < 40:
        score = 1
    elif bits < 60:
        score = 2
    elif bits < 80:
        score = 3
    else:
        score = 4
    return PasswordStrength(score, _LABELS[score], round(bits, 1))
