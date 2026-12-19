# Contributing to StealthPixAI

Thanks for considering a contribution!

## Ways to help

- Report reproducible bugs.
- Suggest practical features and usability improvements.
- Improve documentation and examples.
- Add tests for edge cases and security-sensitive behavior.
- Improve accessibility, packaging, and cross-platform support.

Contributions must follow the [Terms of Use](TERMS.md): features whose main purpose is to break the law or hide wrongdoing will not be accepted.

## Before opening a pull request

1. Search existing issues and pull requests.
2. Open an issue for large changes so the direction can be discussed.
3. Keep changes focused and explain the user benefit.
4. Add or update tests for behavior changes.
5. Update documentation when commands, features, or limitations change.

## Local development

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -e ".[dev]"
pytest
streamlit run app.py
```

## Project layout

- `src/stealthpixai/`: the library and the command-line tool. Keep it free of Streamlit imports.
- `webapp/`: the Streamlit interface (`main.py` builds the menu, `views.py` holds the pages, `theme.py` the design).
- `TERMS.md` and `PRIVACY.md` are shown inside the app. If you change what the app does with data, update `PRIVACY.md` in the same pull request.

## Security-sensitive changes

Do not invent cryptography. Prefer well-reviewed primitives from the `cryptography` package. Never implement custom ciphers, weaken authentication, log or store plaintext, passwords, or uploaded images, load external scripts, fonts, or trackers, or describe LSB embedding as undetectable. Explain security trade-offs in the pull request.

## Pull requests

Include:
- What changed and why.
- How it was tested.
- Screenshots for visible UI changes, when useful.
- Any compatibility or security implications.

By contributing, you agree that your contributions are provided under the project's MIT License.
