# Privacy Notice

_Last updated: 19 December 2026_

StealthPixAI is designed to collect nothing. This notice explains what happens to the data you give it.

## Summary

- No accounts, no ads, no analytics, no tracking.
- Images, messages, and passwords are processed **in memory only**, for your current session.
- StealthPixAI does not write your data to disk, to a database, or to logs.
- StealthPixAI does not send your data to any third party, cloud service, or AI service.
- When you run it yourself, the interface loads no external fonts, scripts, or trackers. The online demo loads its Python runtime from a public CDN (see below).

## What is processed

| Data | Why | How long |
| --- | --- | --- |
| PNG images you upload | To embed, extract, or scan a hidden message | Until you wipe the session or close the tab |
| The message you type | To encrypt and embed it | Until you wipe the session or close the tab |
| Your password | To derive the encryption key | Only while the session is open; it is never stored or logged |
| The output image or recovered text | So you can download or copy it | Until you wipe the session or close the tab |

Use **Wipe session** in the footer of every page to clear your inputs and results at any time.

## Cookies

The web interface uses one strictly necessary security cookie set by the Streamlit framework to protect forms against cross-site request forgery (XSRF). It contains no personal data and is not used for tracking. Streamlit usage statistics are switched off (`gatherUsageStats = false`).

## Command-line tool and library

The command-line tool and the Python library run entirely on your own device and send nothing over the network.

## Online demo

The online demo at `claniel.github.io/StealthPixAI` runs the whole app **inside your browser tab** with Pyodide (Python compiled to WebAssembly). Your images, messages, and passwords are processed in the tab and are never sent to any server.

To start, the page downloads program files: the page itself from GitHub Pages, and the Python runtime and libraries from the jsDelivr CDN. Like any website, these services can see your IP address and browser type when they deliver the files, and may keep standard logs; their own privacy policies apply. The demo sets no cookies of its own. Closing the tab discards everything.

## Hosted copies

If you use a copy of StealthPixAI hosted by someone else, the operator and their hosting provider may keep standard server logs (for example IP address, time, and requested page). Those logs are outside the control of StealthPixAI; the operator's own privacy policy applies to them. Running StealthPixAI on your own computer avoids this entirely.

## Your rights

Because StealthPixAI does not keep personal data, there is nothing to access, export, or delete after your session ends. For server logs of a hosted copy, contact its operator.

## Changes

This notice may be updated. The date at the top shows the current version.
