import pytest

from crypto_utils import DecryptionError, decrypt_message, encrypt_message


def test_encrypt_decrypt_round_trip():
    payload = encrypt_message("hello StealthPixAI", "correct horse battery staple")
    assert decrypt_message(payload, "correct horse battery staple") == "hello StealthPixAI"


def test_wrong_password_is_rejected():
    payload = encrypt_message("secret", "right-password")
    with pytest.raises(DecryptionError):
        decrypt_message(payload, "wrong-password")


def test_empty_message_is_rejected():
    with pytest.raises(ValueError):
        encrypt_message("", "password")
