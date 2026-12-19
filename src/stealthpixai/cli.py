"""Command-line interface for StealthPixAI."""

from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from . import __version__, decode_message, encode_message
from .analysis import scan_image
from .crypto import DecryptionError
from .steganography import SteganographyError


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stealthpixai",
        description="Encrypt text and hide it inside a PNG image.",
        epilog="Lawful use only. See TERMS.md for the rules of use.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    hide = commands.add_parser("hide", help="Encrypt a text file and embed it in a PNG.")
    hide.add_argument("--image", required=True, type=Path, help="Carrier PNG image.")
    hide.add_argument("--message-file", required=True, type=Path, help="UTF-8 text file to hide.")
    hide.add_argument("--output", required=True, type=Path, help="Output PNG path.")

    reveal = commands.add_parser("reveal", help="Extract and decrypt a hidden message.")
    reveal.add_argument("--image", required=True, type=Path, help="PNG containing the hidden message.")
    reveal.add_argument(
        "--output",
        type=Path,
        help="Optional output text file. If omitted, the message is printed to stdout.",
    )

    scan = commands.add_parser(
        "scan", help="Check an image for a StealthPixAI signature (no password needed)."
    )
    scan.add_argument("--image", required=True, type=Path, help="Image to inspect.")
    return parser


def _scan(image: Image.Image) -> int:
    report = scan_image(image)
    red, green, blue = report.lsb_ones_ratio
    print(f"Image:      {report.width}x{report.height} {report.image_format or '?'} ({report.mode})")
    print(f"Capacity:   {report.capacity_bytes:,} bytes of text")
    print(f"LSB ones:   R {red:.3f}  G {green:.3f}  B {blue:.3f}")
    if report.has_payload:
        print(f"Signature:  FOUND ({report.payload_bytes:,} bytes embedded)")
        return 0
    print("Signature:  not found")
    return 3


def main() -> int:
    args = _parser().parse_args()

    try:
        with Image.open(args.image) as image:
            if args.command == "scan":
                return _scan(image)

            password = getpass.getpass("Password: ")
            if not password:
                print("Error: password must not be empty.", file=sys.stderr)
                return 2

            if args.command == "hide":
                message = args.message_file.read_text(encoding="utf-8")
                result = encode_message(image, message, password)
                args.output.write_bytes(result)
                print(f"Encrypted message saved to {args.output}")
                return 0

            message = decode_message(image, password)
            if args.output:
                args.output.write_text(message, encoding="utf-8")
                print(f"Message saved to {args.output}")
            else:
                sys.stdout.write(message)
                if not message.endswith("\n"):
                    sys.stdout.write("\n")
            return 0
    except (OSError, UnicodeError, UnidentifiedImageError, SteganographyError, DecryptionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
