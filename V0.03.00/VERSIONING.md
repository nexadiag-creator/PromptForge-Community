# PromptForge V0.03.00 - Versioning (factual, 2026-12-07)

## Current public state
- **v0.2.1**: published Python wheel/sdist release (GitHub). Remains the previous Python package release line. No PyPI publication.
- **v0.3.0rc1**: published GitHub **pre-release** (earlier RC). Not stable/latest.
- **v0.3.0**: published GitHub **pre-release** (tag on `8b11b19`), not marked latest/stable. Assets include wheel/sdist and Windows installer (`PromptForge-Setup-0.3.0.exe`, **unsigned**, SHA-256 `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`).

## Distribution status
- Windows installer: published on v0.3.0 pre-release (unsigned). Local `winget install --manifest` tested OK (hash verified, ARP matched ProductCode).
- WinGet: manifest PR [microsoft/winget-pkgs#499099](https://github.com/microsoft/winget-pkgs/pull/499099) **open / in validation**. **Not indexed/available** until merged.
- PyPI: not published.

## Known limitations (v0.3.0 installer)
- Not code-signed (SmartScreen warning possible on browser download; SmartScreen/Sandbox not fully tested).
- `promptforge` CLI not added to PATH by installer (planned for later).
- Windows Sandbox / admin qualification not fully validated.

## Naming
- `V0.03.00/` = source tree directory for the 0.3.x line (not a version claim).
- `0.3.0rc1` = earlier pre-release. `0.3.0` = pre-release. Stable `0.3.0`/later requires explicit qualification decision.
