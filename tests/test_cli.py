from pathlib import Path

from PIL import Image

from stealthpixai import decode_message, encode_message
from stealthpixai.cli import main


def test_cli_hide_and_reveal(tmp_path, monkeypatch, capsys):
    carrier = tmp_path / "carrier.png"
    secret = tmp_path / "secret.txt"
    hidden = tmp_path / "hidden.png"
    recovered = tmp_path / "recovered.txt"
    Image.new("RGB", (256, 256), (80, 120, 160)).save(carrier)
    secret.write_text("CLI smoke test — héllo ✓", encoding="utf-8")

    monkeypatch.setattr("getpass.getpass", lambda prompt: "cli-test-password")
    monkeypatch.setattr(
        "sys.argv",
        ["stealthpixai", "hide", "--image", str(carrier),
         "--message-file", str(secret), "--output", str(hidden)],
    )
    assert main() == 0
    assert hidden.exists()
    assert decode_message(Image.open(hidden), "cli-test-password") == secret.read_text(encoding="utf-8")

    monkeypatch.setattr(
        "sys.argv",
        ["stealthpixai", "reveal", "--image", str(hidden), "--output", str(recovered)],
    )
    assert main() == 0
    assert recovered.read_text(encoding="utf-8") == secret.read_text(encoding="utf-8")


def test_cli_rejects_empty_password(tmp_path, monkeypatch, capsys):
    carrier = tmp_path / "carrier.png"
    Image.new("RGB", (64, 64)).save(carrier)
    monkeypatch.setattr("getpass.getpass", lambda prompt: "")
    monkeypatch.setattr(
        "sys.argv",
        ["stealthpixai", "reveal", "--image", str(carrier)],
    )
    assert main() == 2
    assert "password must not be empty" in capsys.readouterr().err


def test_cli_scan_reports_signature(tmp_path, monkeypatch, capsys):
    clean = tmp_path / "clean.png"
    hidden = tmp_path / "hidden.png"
    Image.new("RGB", (128, 128), (9, 9, 9)).save(clean)
    hidden.write_bytes(encode_message(Image.open(clean), "scan me", "pw"))

    monkeypatch.setattr("sys.argv", ["stealthpixai", "scan", "--image", str(clean)])
    assert main() == 3
    assert "not found" in capsys.readouterr().out

    monkeypatch.setattr("sys.argv", ["stealthpixai", "scan", "--image", str(hidden)])
    assert main() == 0
    assert "FOUND" in capsys.readouterr().out
