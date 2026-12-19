# Contributing to StealthPixAI

Thanks for considering a contribution!

## Ways to help

- Report reproducible bugs.
- Suggest practical features and usability improvements.
- Improve documentation and examples.
- Add tests for edge cases and security-sensitive behavior.
- Improve accessibility, packaging, and cross-platform support.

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

## Security-sensitive changes

Do not invent cryptography. Prefer well-reviewed primitives from the `cryptography` package. Never implement custom ciphers, weaken authentication, log plaintext or passwords, or describe LSB embedding as undetectable. Explain security trade-offs in the pull request.

## Pull requests

Include:
- What changed and why.
- How it was tested.
- Screenshots for visible UI changes, when useful.
- Any compatibility or security implications.

By contributing, you agree that your contributions are provided under the project's MIT License.
