# PromptForge v0.3.0 (GitHub pre-release)

> **v0.3.0 is published as a GitHub pre-release (not latest/stable).** Tag on `8b11b19`. Windows installer is **unsigned** (SHA-256 `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`). `v0.3.0rc1` remains an earlier published pre-release. v0.2.1 remains the previous Python wheel/sdist release line; no PyPI publication.

**Local Prompt Engineering Toolkit** — create, organize, filter and export your own prompt text by category, function and LLM label. No provider is called.

## Installation (Windows installer)

Download from the [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0): `PromptForge-Setup-0.3.0.exe` (**unsigned**, per-user). Verify SHA-256 before running:

```powershell
Get-FileHash .\PromptForge-Setup-0.3.0.exe -Algorithm SHA256
# Expected: CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2
```

Known limitation: `promptforge` CLI is not added to PATH by the installer. WinGet manifest is **in validation** (microsoft/winget-pkgs #499099), **not yet indexed/available**.

## Installation (Python wheel)

Wheel assets are attached to the [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0) and [v0.3.0rc1 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0rc1). No PyPI publication.

```powershell
py -m pip install .\promptforge-0.3.0-py3-none-any.whl
promptforge --help
promptforge-gui
```

The runtime/CLI dependencies are installed with the wheel. The wheel installs the `promptforge-gui` launcher, but the GUI also needs PySide6. If you installed the wheel and the GUI dependency is missing, install it directly:

```powershell
py -m pip install "PySide6>=6.6"
```

When installing from a source checkout instead, run this from the repository root:

```powershell
cd V0.03.00
py -m pip install ".[gui]"
```

## Project guarantees and limits

- Free, local-first, no account, no mandatory remote service.
- LLM names are organizational labels only; PromptForge does not call providers.
- The public Community distribution is code-only and contains no bundled private prompt library.
- The first-run library is empty. User prompts are stored outside the installed package.
- Native JSON is the fidelity-preserving backup/import format. Markdown is readable interchange, not a lossless backup.
- File locking is best-effort advisory; do not interpret it as full multi-process transaction isolation.

## Qualification status (2026-12-07)

v0.3.0 is published as a **GitHub pre-release** (not stable/latest). Reported evidence: CI Linux+Windows green, local Windows install/GUI smoke, local `winget install --manifest` OK (hash verified, ARP matched ProductCode), local Defender scan no detection.
**Not tested / not claimed:** Windows 11, SmartScreen on browser download, Windows Sandbox, full admin qualification, DPI 125%/150%, Authenticode signature, PyPI. WinGet submission is in validation (not indexed).

See:
- `RELEASE_NOTES_0.3.0.md` (current pre-release notes)
- `RELEASE_NOTES_0.3.0rc1.md` (earlier RC pre-release)
- `PROMPTFORGE_V030_RELEASE_READINESS.md` (working readiness/history; see status banner)
- `PROMPTFORGE_V030_QUALIFICATION_REPORT.md` (historical qualification report)
- `ARCHITECTURE_DATA_INTEGRITY.md` (architecture/integrity notes)

## Privacy for qualification

Use only disposable synthetic data roots. Never use or inspect the user's real `%APPDATA%\PromptForge` data or private prompt library in tests, screenshots, builds or public artifacts.
