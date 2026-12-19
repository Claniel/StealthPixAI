<div align="center">

<img src="assets/logo.svg" alt="StealthPixAI" width="360">

### Hide a message. Encrypt it. Keep it inside an image.

[![Tests](https://github.com/Claniel/StealthPixAI/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Claniel/StealthPixAI/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Lawful use only](https://img.shields.io/badge/use-lawful%20only-ffc857.svg)](TERMS.md)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%9D%A4-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/Claniel)

**StealthPixAI** encrypts text with a password and embeds the encrypted bytes into a PNG image using least-significant-bit (LSB) steganography. It comes with a terminal-style web app, a command-line tool, and a small Python library.

[![Try it in your browser](https://img.shields.io/badge/%3E_try_it-in_your_browser-00ff9c?style=for-the-badge&labelColor=040806)](https://claniel.github.io/StealthPixAI/)

No install, no sign-up. The whole app runs **inside your browser tab** (Python compiled to WebAssembly), so your image, message and password never reach a server.

<img src="docs/demo.gif" alt="Demo: a message is encrypted into a PNG, the PNG is downloaded, then decoded with the password" width="90%">

</div>

## Features

- **Encrypt first:** AES-256-GCM authenticated encryption with an scrypt-derived key and a fresh random salt and nonce for every message.
- **Embed in PNG:** the payload is written into the lowest bit of each R, G and B value; the image looks unchanged.
- **Tamper detection:** a wrong password or a single flipped bit is detected before any text is shown.
- **Scanner:** check any PNG for a StealthPixAI signature and view its bit-plane, no password needed.
- **Modern web app:** top menu, hacker terminal design, live capacity and password-strength meters, payload bit map, mobile layout.
- **Private by design:** no accounts, no analytics, no external fonts or scripts; data lives in memory for your session only, with a one-click **Wipe session**.
- **Rules built in:** the tools unlock only after the visitor accepts the [Terms of Use](TERMS.md) and [Privacy Notice](PRIVACY.md).
- **Fast:** bit packing uses byte tables and big-integer arithmetic instead of per-bit Python loops (a 200 KB message embeds in well under a second).

## Rules of use

StealthPixAI is an educational privacy tool. **Use it only for lawful purposes and only with images you have the right to use.** Never use it to hide illegal content, malware, or stolen data, or to bypass security rules without permission. Read the full [Terms of Use](TERMS.md) and the [Privacy Notice](PRIVACY.md) before using it.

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
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows CMD | `.venv\Scripts\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

Install and launch:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
streamlit run app.py
```

Streamlit prints a local URL (usually `http://localhost:8501`). The package also installs a `stealthpixai` command for terminal workflows.

### Browser-only build

The online demo is the same app running on [stlite](https://github.com/whitphx/stlite) (Streamlit on Pyodide). Build it yourself with:

```bash
python scripts/build_site.py _site       # then serve _site/ with any static web server
python -m http.server -d _site 8000      # for example
```

## Web app

Use the [online demo](https://claniel.github.io/StealthPixAI/) or run it yourself (see [Quick start](#quick-start)).

![StealthPixAI home screen](docs/screenshots/home.png)

The top menu has six sections:

| Section | What it does |
| --- | --- |
| **Home** | Overview, how it works, and shortcuts to the tools. |
| **Encode** | Upload a PNG, write a message, choose a password, download the encoded PNG. |
| **Decode** | Upload an encoded PNG, enter the password, copy or save the message. |
| **Scan** | Look for a StealthPixAI signature and visualise the lowest bits. |
| **Manual** | Quick start, technical details, command line, FAQ. |
| **Rules** | Terms of Use and Privacy Notice; accept or withdraw acceptance. |

<table>
<tr>
<td><img src="docs/screenshots/encode.png" alt="Encode page"></td>
<td><img src="docs/screenshots/decode.png" alt="Decode page"></td>
</tr>
<tr>
<td align="center">Encode</td>
<td align="center">Decode</td>
</tr>
</table>

![Scan page](docs/screenshots/scan.png)

## Command-line usage

The CLI asks for the password interactively so it is never written to shell history or shown as a command-line argument.

```bash
stealthpixai hide   --image carrier.png --message-file secret.txt --output encoded.png
stealthpixai reveal --image encoded.png
stealthpixai reveal --image encoded.png --output recovered.txt
stealthpixai scan   --image encoded.png      # no password needed; exit code 0 = signature found
```

## Python library

```python
from PIL import Image
from stealthpixai import decode_message, detect_payload, encode_message

with Image.open("carrier.png") as carrier:
    encoded_png = encode_message(carrier, "A private note", "use-a-long-password")

with open("encoded.png", "wb") as output:
    output.write(encoded_png)

with Image.open("encoded.png") as image:
    print(detect_payload(image))  # embedded size in bytes, or None
    print(decode_message(image, "use-a-long-password"))
```

## How it works

1. Generate a cryptographically random 16-byte salt and 12-byte nonce.
2. Derive a 256-bit key from the password with scrypt (N = 2^14, r = 8, p = 1).
3. Encrypt the UTF-8 message with AES-GCM (including its 128-bit authentication tag).
4. Write the payload into the RGB least-significant bits, row by row from the top-left pixel.
5. On reveal, check the marker and length, then let AES-GCM authenticate and decrypt the payload.

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 4 B | Magic `SPAI` |
| 4 | 16 B | scrypt salt |
| 20 | 12 B | AES-GCM nonce |
| 32 | 4 B | Ciphertext length (big-endian) |
| 36 | n + 16 B | Ciphertext + authentication tag |

Capacity is `width x height x 3 / 8 - 52` bytes of text (about 760 KB for a 1920x1080 image).

## Important limitations

- **PNG only:** JPEG recompression destroys LSB data. Resizing, cropping, filters, colour correction, and most chat apps and social networks also corrupt the payload. Share the encoded PNG as a file.
- **Not undetectable:** LSB changes can be found by steganalysis, and the `SPAI` marker shows that an image carries a payload. Encryption protects the content, not the fact that pixels changed.
- **Password recovery is impossible:** if you lose the password, the message is lost.
- **No independent audit:** do not rely on StealthPixAI where safety, liberty, or life depends on secrecy.

## Run the tests

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

GitHub Actions runs the test suite on every push and pull request.

## Project structure

```text
StealthPixAI/
├── .github/                 # tests, demo publishing, issue and pull request templates
├── .streamlit/config.toml   # theme and privacy-safe server settings
├── assets/                  # logo and icon (SVG)
├── docs/                    # screenshots, demo GIF, social preview
├── src/stealthpixai/        # library and CLI
│   ├── analysis.py          # scanner, bit-plane view, password strength
│   ├── cli.py
│   ├── crypto.py            # scrypt + AES-256-GCM
│   └── steganography.py     # PNG LSB embedding and extraction
├── webapp/                  # Streamlit interface
│   ├── main.py              # page setup and top menu
│   ├── views.py             # Home, Encode, Decode, Scan, Manual, Rules
│   ├── legal.py             # rules gate
│   ├── theme.py             # hacker theme and HTML blocks
│   ├── nav.py
│   └── state.py
├── site/index.html          # page for the browser-only demo
├── scripts/build_site.py    # builds the browser-only demo
├── tests/
├── app.py                   # streamlit run app.py
├── TERMS.md
├── PRIVACY.md
├── SECURITY.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── ROADMAP.md
├── CITATION.cff
├── LICENSE
├── pyproject.toml
└── requirements.txt
```

## Contributing

Bug reports, feature ideas, documentation improvements, and pull requests are welcome. If StealthPixAI is useful or fun to you, a ⭐ helps other people find it, and you can support it on [GitHub Sponsors](https://github.com/sponsors/Claniel).

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
- Use the issue templates for bug reports and feature requests.
- Report security vulnerabilities privately as described in [SECURITY.md](SECURITY.md).
- See [ROADMAP.md](ROADMAP.md) for planned improvements.

## Related projects

- [PostSafe](https://github.com/Claniel/PostSafe): see what your photo gives away before you post it. Finds GPS data, addresses, street signs and faces, and blurs them, all on your device.

## License

Released under the [MIT License](LICENSE). Use is subject to the [Terms of Use](TERMS.md).
