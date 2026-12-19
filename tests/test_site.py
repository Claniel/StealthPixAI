"""The browser-only demo build includes every file the app needs."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("tomllib")  # the build script needs Python 3.11+

ROOT = Path(__file__).resolve().parent.parent


def test_build_site(tmp_path):
    out = tmp_path / "site"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py"), str(out)], check=True)
    config = json.loads((out / "stlite.json").read_text(encoding="utf-8"))
    files = set(config["files"])
    expected = {"app.py", "TERMS.md", "PRIVACY.md"}
    expected |= {str(p.relative_to(ROOT)) for p in (ROOT / "webapp").glob("*.py")}
    expected |= {str(p.relative_to(ROOT)) for p in (ROOT / "src" / "stealthpixai").glob("*.py")}
    assert expected <= files
    for name in files:
        assert (out / "app" / name).is_file(), name
    assert (out / "index.html").is_file()
    assert config["streamlitConfig"]["theme.primaryColor"] == "#00ff9c"
    assert "server.enableXsrfProtection" not in config["streamlitConfig"]
