"""Authenticated encryption helpers."""

import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32


class DecryptionError(ValueError):
    """Wrong password or modified encrypted payload."""


def _derive_key(password: str, salt: bytes) -> bytes:
    if not isinstance(password, str) or not password:
        raise ValueError("Password must not be empty.")
    kdf = Scrypt(salt=salt, length=KEY_SIZE, n=2**14, r=8, p=1)
    return kdf.derive(password.encode("utf-8"))


def encrypt_message(message: bytes, password: str) -> tuple[bytes, bytes, bytes]:
    """Return a fresh salt, nonce, and AES-GCM ciphertext."""
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    ciphertext = AESGCM(_derive_key(password, salt)).encrypt(nonce, message, None)
    return salt, nonce, ciphertext


def decrypt_message(salt: bytes, nonce: bytes, ciphertext: bytes, password: str) -> bytes:
    """Decrypt and authenticate a ciphertext."""
    try:
        return AESGCM(_derive_key(password, salt)).decrypt(nonce, ciphertext, None)
    except InvalidTag as exc:
        raise DecryptionError("Wrong password or corrupted hidden data.") from exc
