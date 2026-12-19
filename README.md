<div align="center">

# StealthPixAI

### Hide a message. Encrypt it. Keep it inside an image.

[![Tests](https://github.com/Claniel/StealthPixAI/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Claniel/StealthPixAI/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Issues](https://img.shields.io/github/issues/Claniel/StealthPixAI)](https://github.com/Claniel/StealthPixAI/issues)

**StealthPixAI** is a desktop-friendly web app that encrypts text with a password and embeds the encrypted bytes into a PNG image using least-significant-bit (LSB) steganography.

Created by **[Claniel](https://github.com/Claniel)**.

</div>

---

## Why StealthPixAI?

Sending a secret message and protecting its contents are two different problems. StealthPixAI combines authenticated encryption with a simple image-based carrier workflow:

- **Encrypt first:** messages are protected with AES-256-GCM.
- **Derive keys safely:** scrypt turns a password into an encryption key using a fresh random salt.
- **Embed in PNG:** encrypted bytes are stored in RGB channel least-significant bits.
- **Verify on reveal:** AES-GCM detects incorrect passwords and modified payloads.
- **Use a simple UI:** hide and reveal messages from a Streamlit interface.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Claniel/StealthPixAI.git
cd StealthPixAI
python -m venv .venv
```

Activate the virtual environment:

| Platform | Command |
| --- | --- |
| Windows PowerShell | `.venv\\Scripts\\Activate.ps1` |
| Windows CMD | `.venv\\Scripts\\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

Install and launch:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`) to open in your browser. The package also installs a `stealthpixai` command for terminal workflows.

## How to use

### Hide a message

1. Open the **Hide a message** tab.
2. Upload a PNG image to use as the carrier.
3. Enter the text and a strong password.
4. Select **Encrypt and hide**.
5. Download the generated PNG and keep the password somewhere safe.

### Reveal a message

1. Open the **Reveal a message** tab.
2. Upload the generated PNG.
3. Enter the same password.
4. Select **Extract message** to authenticate and reveal the text.

## Command-line usage

The CLI asks for the password interactively so it does not need to be written in shell history or passed as a visible command-line argument.

Hide a UTF-8 text file inside a PNG:

```bash
stealthpixai hide --image carrier.png --message-file secret.txt --output hidden.png
```

Extract the message:

```bash
stealthpixai reveal --image hidden.png
```

To save the extracted text instead of printing it:

```bash
stealthpixai reveal --image hidden.png --output recovered.txt
```

## Run the tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

GitHub Actions runs the test suite on pushes and pull requests.

## Technical overview

1. Generate a cryptographically random 16-byte salt and 12-byte nonce.
2. Derive a 256-bit key from the password with scrypt.
3. Encrypt the UTF-8 message using AES-GCM (including its 128-bit authentication tag).
4. Store a format marker, salt, nonce, ciphertext length, and ciphertext in RGB LSBs.
5. During extraction, validate the format and length, then let AES-GCM authenticate and decrypt the payload.

The implementation lives in `src/stealthpixai/` and can also be imported by other Python projects:

```python
from PIL import Image
from stealthpixai import encode_message, decode_message

with Image.open("carrier.png") as carrier:
    encoded_png = encode_message(carrier, "A private note", "use-a-long-password")

with open("message.png", "wb") as output:
    output.write(encoded_png)

with Image.open("message.png") as hidden_image:
    message = decode_message(hidden_image, "use-a-long-password")
    print(message)
```

## Important limitations

- **PNG only:** JPEG recompression is lossy and will usually destroy LSB data. Resizing, cropping, filtering, color correction, and social-media processing may also corrupt the payload.
- **Not undetectable:** LSB changes can be detected by steganalysis. Encryption protects message contents; it does not conceal the existence of modified pixels from a capable analyst.
- **Capacity is limited:** the image must have enough RGB channel capacity for the header, ciphertext, and authentication tag. The app displays an estimated maximum text size.
- **Password recovery is impossible:** if you lose the password, the message cannot be recovered.
- **Keep the output intact:** save and share the generated PNG as a file; do not convert it to JPEG or edit it.

StealthPixAI is an educational and personal privacy project. It is not a substitute for a reviewed secure communication system and should not be relied on for high-risk or life-critical situations without independent security review.

## Project structure

```text
StealthPixAI/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── workflows/tests.yml
│   ├── dependabot.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── src/stealthpixai/
│   ├── __init__.py
│   ├── crypto.py
│   └── steganography.py
├── tests/
├── app.py
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── CITATION.cff
├── LICENSE
├── SECURITY.md
├── ROADMAP.md
├── pyproject.toml
└── requirements.txt
```

## Contributing

Bug reports, feature ideas, documentation improvements, and pull requests are welcome.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
- Use the issue templates for bug reports and feature requests.
- Read [SECURITY.md](SECURITY.md) to report a security vulnerability privately.
- See [ROADMAP.md](ROADMAP.md) for planned improvements.

## License

Released under the [MIT License](LICENSE).

---

If StealthPixAI is useful to you, consider **starring the repository** to help others discover it.

**Maintainer:** [Claniel](https://github.com/Claniel)
