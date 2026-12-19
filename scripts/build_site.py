"""Build the browser-only demo (Streamlit running on Pyodide via stlite).

    python scripts/build_site.py [output_dir]      # default: _site

The output is a static folder: host it on GitHub Pages or any static web server.
"""

from __future__ import annotations

import json
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = ["app.py", "TERMS.md", "PRIVACY.md", "assets/*.svg", "webapp/*.py", "src/stealthpixai/*.py"]
SKIP_CONFIG = {"server.maxUploadSize", "server.enableXsrfProtection", "browser.gatherUsageStats"}


def streamlit_config() -> dict[str, object]:
    data = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    flat = {f"{section}.{key}": value for section, values in data.items() for key, value in values.items()}
    return {key: value for key, value in flat.items() if key not in SKIP_CONFIG}


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"
    if out.exists():
        shutil.rmtree(out)
    files = sorted({str(p.relative_to(ROOT)) for pattern in PATTERNS for p in ROOT.glob(pattern)})
    for name in files:
        target = out / "app" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
    shutil.copy2(ROOT / "site" / "index.html", out / "index.html")
    preview = ROOT / "docs" / "social-preview.png"
    if preview.exists():
        shutil.copy2(preview, out / "social-preview.png")
    (out / "stlite.json").write_text(
        json.dumps({"files": files, "streamlitConfig": streamlit_config()}, indent=1), encoding="utf-8"
    )
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {out} with {len(files)} app files")


if __name__ == "__main__":
    main()
