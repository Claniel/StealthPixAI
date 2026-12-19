"""Password-based authenticated encryption helpers for StealthPixAI."""
from __future__ import annotations

import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"SPAI"
FORMAT_VERSION = 1
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
AAD = b"StealthPixAI:v1"


class DecryptionError(ValueError):
    """Raised when an encrypted payload cannot be authenticated or decoded."""


def _derive_key(password: str, salt: bytes) -> bytes:
    if not password:
        raise ValueError("A password is required.")
    kdf = Scrypt(salt=salt, length=KEY_SIZE, n=2**14, r=8, p=1)
    return kdf.derive(password.encode("utf-8"))


def encrypt_message(message: str, password: str) -> bytes:
    """Encrypt UTF-8 text and return a versioned binary payload."""
    if not message:
        raise ValueError("The message cannot be empty.")
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    key = _derive_key(password, salt)
    ciphertext = AESGCM(key).encrypt(nonce, message.encode("utf-8"), AAD)
    return bytes([FORMAT_VERSION]) + salt + nonce + ciphertext


def decrypt_message(payload: bytes, password: str) -> str:
    """Decrypt a payload, rejecting unsupported versions and wrong passwords."""
    minimum_size = 1 + SALT_SIZE + NONCE_SIZE + 16
    if len(payload) < minimum_size or payload[0] != FORMAT_VERSION:
        raise DecryptionError("The hidden data is invalid or uses an unsupported format.")

    offset = 1
    salt = payload[offset : offset + SALT_SIZE]
    offset += SALT_SIZE
    nonce = payload[offset : offset + NONCE_SIZE]
    offset += NONCE_SIZE
    ciphertext = payload[offset:]

    try:
        key = _derive_key(password, salt)
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, AAD)
        return plaintext.decode("utf-8")
    except (ValueError, UnicodeDecodeError) as exc:
        raise DecryptionError("Wrong password or corrupted hidden message.") from exc
    except Exception as exc:
        # InvalidTag is intentionally presented as the same user-facing error
        # as a wrong password, avoiding unnecessary detail leakage.
        raise DecryptionError("Wrong password or corrupted hidden message.") from exc
