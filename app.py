"""StealthPixAI web interface. Run with: streamlit run app.py"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT / "src") not in sys.path:
    # Lets the app run from a plain checkout (for example on Streamlit Community Cloud)
    # without installing the package first.
    sys.path.insert(0, str(ROOT / "src"))

from webapp.main import run  # noqa: E402

run()
