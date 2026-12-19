# Security Policy

## Supported versions

Security fixes are applied to the latest code on the `main` branch. There are no stable releases yet.

## Reporting a vulnerability

Please do not publish exploitable details in a public issue.

Use GitHub's **Report a vulnerability** option on this repository's Security tab to contact the maintainer privately. Include:
- A clear description and potential impact.
- Steps to reproduce or a minimal proof of concept.
- Affected commit, version, and environment.

Please allow reasonable time for investigation and a fix before public disclosure.

## Security scope and limitations

StealthPixAI uses AES-256-GCM for authenticated encryption and scrypt for password-based key derivation. The LSB carrier technique is not designed to resist steganalysis, and the unencrypted `SPAI` marker shows that an image carries a payload. Do not rely on this project for anonymity, protection against a determined forensic analyst, or high-risk communications without an independent security review.

Never send passwords, private keys, or sensitive payloads in bug reports.
