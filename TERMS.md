# Terms of Use

_Last updated: 19 December 2026_

These Terms of Use ("Terms") are the rules for using StealthPixAI: its web interface, its command-line tool, and its Python library (together, "StealthPixAI"). By using StealthPixAI you agree to these Terms. If you do not agree, do not use it.

## 1. What StealthPixAI is

StealthPixAI is a free, open-source educational privacy tool. It encrypts a text message with a password (AES-256-GCM with an scrypt-derived key) and stores the encrypted bytes in the least-significant bits of a PNG image. It is built for learning, research, teaching, and lawful personal privacy.

## 2. Permitted use

You may use StealthPixAI to:

- protect your own private notes and messages;
- exchange private messages with people who agreed to receive them;
- learn, teach, and research cryptography and steganography;
- run authorized security exercises, classroom labs, and capture-the-flag (CTF) challenges.

## 3. Prohibited use

You must not use StealthPixAI to:

1. break any law or regulation that applies to you, to the recipient, or to the content, or help anyone else do so;
2. hide, store, or share illegal content of any kind, including child sexual abuse material;
3. hide, deliver, or control malware, exploits, or stolen data;
4. plan, coordinate, or support violence, terrorism, fraud, extortion, harassment, or stalking;
5. bypass the security, monitoring, or data-loss-prevention rules of a network, employer, school, or system without permission from its owner;
6. use images you have no right to use, or infringe copyright, trademark, privacy, or other rights;
7. share another person's personal data without a lawful basis;
8. break export-control, sanctions, or encryption laws that apply to you.

## 4. Your responsibilities

- You are solely responsible for the messages you hide, the images you use, and the people you share them with.
- You are responsible for following the laws of your country and of every recipient's country, including laws on encryption.
- Use only images that you own or have permission to use.
- Keep your password safe. It cannot be recovered or reset; without it the message is lost.
- Do not use StealthPixAI if you are under the minimum age required by the law of your country to agree to these Terms, unless a parent or guardian agrees for you.

## 5. No guarantees

StealthPixAI is provided **"as is"**, without warranty of any kind, as stated in the [MIT License](LICENSE).

- Encryption protects the **content** of a message. It does **not** hide that an image was modified: least-significant-bit changes can be detected by steganalysis.
- JPEG conversion, resizing, editing, or upload to services that recompress images will destroy the hidden data.
- The code has not been independently audited. Do not rely on it where safety, liberty, or life depends on secrecy.

## 6. Limitation of liability

To the fullest extent permitted by law, the authors and contributors are not liable for any claim, damage, loss, or other liability arising from the use of StealthPixAI or from the inability to use it, including lost messages, lost passwords, or misuse by others.

## 7. Hosted copies

Anyone may run StealthPixAI on their own computer or server. If you use a copy that someone else hosts, that operator is responsible for running it and must follow the laws that apply to them; their own terms and privacy policy may also apply. Operators should publish these Terms and the [Privacy Notice](PRIVACY.md) next to their instance.

## 8. Open-source license

The source code is licensed under the [MIT License](LICENSE). These Terms set the rules for using the application. They do not reduce the rights the MIT License gives you over the code, but no license makes an unlawful use lawful.

## 9. Reporting

- Report misuse of a hosted copy to the operator of that copy.
- Report security vulnerabilities privately as described in [SECURITY.md](SECURITY.md).
- Never send passwords or hidden message contents in a report.

## 10. Changes

These Terms may be updated. The date at the top shows the current version. Using StealthPixAI after a change means you accept the updated Terms.

_These Terms are written in plain language and are not legal advice. If you are unsure whether a use is lawful where you live, ask a qualified lawyer before using StealthPixAI._
