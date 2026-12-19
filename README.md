# StealthPixAI

**Hide encrypted messages inside images.**

StealthPixAI is an open-source steganography app. It encrypts text with a password and embeds the ciphertext into the least significant bits (LSBs) of an image.

> **Created by [Claniel](https://github.com/Claniel).**

## Features

- AES-256-GCM authenticated encryption.
- Password-based key derivation with scrypt and a random salt.
- LSB embedding in RGB image channels.
- Streamlit interface for hiding and extracting messages.
- Capacity checks and clear errors for invalid images or passwords.

## Important limitations

- Use PNG images. JPEG recompression, resizing, filtering, and many edits can destroy hidden data.
- LSB steganography is not guaranteed to evade statistical steganalysis. This is an educational privacy tool, not a guarantee of anonymity or undetectability.
- The encrypted payload takes space; available capacity depends on image dimensions.
- Keep the original PNG and remember your password. There is no password recovery.

## Install

Requires Python 3.10+.

```bash
git clone https://github.com/Claniel/StealthPixAI.git
cd StealthPixAI
python -m venv .venv
```

Activate the environment (Windows: `.venv\\Scripts\\activate`; macOS/Linux: `source .venv/bin/activate`), then:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## How it works

1. Generate a random salt and nonce.
2. Derive a 256-bit key from the password with scrypt.
3. Encrypt and authenticate the message with AES-GCM.
4. Embed a small format header and ciphertext in RGB channel LSBs.
5. On extraction, read the header and payload; AES-GCM verifies the password and integrity.

## Project structure

```text
StealthPixAI/
├── app.py
├── src/stealthpixai/
│   ├── __init__.py
│   ├── crypto.py
│   └── steganography.py
├── tests/
├── .gitignore
├── LICENSE
├── pyproject.toml
└── requirements.txt
```

## Security notes

Use a long, unique password. AES-GCM detects tampering and incorrect passwords, but does not hide the fact that an image may contain embedded data. This implementation is intended for learning and personal experimentation; obtain independent security review before using it for high-risk communications.

## License

MIT. See [LICENSE](LICENSE).

**Author:** [Claniel](https://github.com/Claniel)
