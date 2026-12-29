# Validation record

The Windows installer is pinned to OpenClaw Windows Hub v2026.12.16 x64.

- Official release: https://github.com/openclaw/openclaw-windows-node/releases/tag/v2026.12.16
- Asset: OpenClawCompanion-Setup-x64.exe
- SHA-256: ebb521fae99694c22aa8888d4eb1f3bf815987817d19783f30ef6b8f01013238
- Install script verifies the downloaded digest and Windows Authenticode signature before launching the installer.
- The CI workflow parses both PowerShell scripts on a Windows runner. This does not replace an installation test on the user's actual PC.
