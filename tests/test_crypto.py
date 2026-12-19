import pytest

from stealthpixai.crypto import DecryptionError, decrypt_message, encrypt_message


def test_encrypt_decrypt_round_trip():
    salt, nonce, ciphertext = encrypt_message("hello".encode(), "correct horse")
    assert decrypt_message(salt, nonce, ciphertext, "correct horse") == b"hello"


def test_wrong_password_fails():
    salt, nonce, ciphertext = encrypt_message(b"secret", "right")
    with pytest.raises(DecryptionError):
        decrypt_message(salt, nonce, ciphertext, "wrong")


def test_empty_password_rejected():
    with pytest.raises(ValueError):
        encrypt_message(b"secret", "")
