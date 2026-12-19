# Roadmap

The roadmap is a living list of priorities, not a promise of release dates. Community feedback and contributions are welcome.

## Core reliability
- [x] Password-based AES-GCM encryption
- [x] PNG LSB encoding and extraction
- [x] Capacity checks and wrong-password handling
- [x] Automated tests and continuous integration
- [x] Fast bit packing without per-bit Python loops
- [x] Image size limit against oversized uploads
- [ ] Expand property-based and malformed-file tests
- [x] Publish tagged releases
- [ ] Installation packages on PyPI

## User experience
- [x] Modern web app with a top menu and terminal theme
- [x] Screenshots and usage walkthrough
- [x] Live capacity and password-strength meters
- [x] Mobile layout and reduced-motion support
- [x] Scanner with bit-plane view and `stealthpixai scan`
- [x] Online demo that runs fully in the browser (stlite / Pyodide)
- [ ] Optional file payload support with strict size limits
- [ ] Keyboard-only accessibility review

## Rules and transparency
- [x] Terms of Use and Privacy Notice, accepted in the app before the tools unlock
- [x] One-click session wipe
- [ ] Document steganalysis trade-offs with reproducible examples
- [ ] Benchmark payload capacity and performance across image sizes
- [ ] Independent security review before making stronger security claims

Want to help? Open an issue or see [CONTRIBUTING.md](CONTRIBUTING.md).
