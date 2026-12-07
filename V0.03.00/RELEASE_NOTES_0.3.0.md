# PromptForge 0.3.0 — Release Notes (pre-release)

## Status (2026-12-07)

- **Published as a GitHub pre-release** (tag `v0.3.0`, tagged commit `8b11b19`). It is not marked latest/stable.
- Windows installer: `PromptForge-Setup-0.3.0.exe` (**unsigned**, per-user). SHA-256: `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`.
- Python assets: `promptforge-0.3.0-py3-none-any.whl` and `promptforge-0.3.0.tar.gz`.
- v0.2.1 remains the previous published Python wheel/sdist release. There is no PyPI publication.

## Installation — Windows

Download the installer from the [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0).

The installer is **unsigned**; Windows may display SmartScreen. Verify its SHA-256 before running:

```powershell
Get-FileHash .\PromptForge-Setup-0.3.0.exe -Algorithm SHA256
# Expected: CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2
```

If you are unsure about the source or hash, do not run the installer. The Windows installer does not add the `promptforge` CLI command to PATH.

## Installation — Python

The v0.3.0 wheel installs the CLI/runtime dependencies. PySide6 is an optional dependency and is not installed automatically.

For a CLI-only installation in Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .\promptforge-0.3.0-py3-none-any.whl
promptforge --help
```

For the desktop GUI, install PySide6 in that **same activated environment**, then launch the GUI:

```powershell
python -m pip install "PySide6>=6.6"
promptforge-gui
```

If the launcher is not found, use `python -m promptforge.gui`. v0.2.1 declared PySide6 as a wheel dependency; v0.3.0 makes it optional.

## Package checksums

Download [SHA256SUMS.txt](https://github.com/nexadiag-creator/PromptForge-Community/releases/download/v0.3.0/SHA256SUMS.txt) from the v0.3.0 release assets. It lists the hashes for the wheel, source archive, and Windows installer.

## WinGet

- Local `winget install --manifest` test: **OK** (hash verified; ARP ProductCode matched).
- PR [microsoft/winget-pkgs #499099](https://github.com/microsoft/winget-pkgs/pull/499099) is open and under validation.
- The package is **not indexed or available** through the public WinGet source until the submission is merged.

## Known limits / not tested

- SmartScreen behavior during browser download and Windows Sandbox have not been tested.
- Full administrator/Sandbox qualification is incomplete.
- No Authenticode signature. No PyPI publication.
- The `promptforge` command is not added to PATH by the Windows installer.
- Windows 11 is not tested.

## Contents

- v0.3.0 improvements across core, prompt library, CLI, and GUI.
- Data-integrity safeguards for save, rename, import, export, backup, and restore.
- Native JSON backup/import format.
- Per-user Inno Setup Windows installer (unsigned), with uninstall preserving user data.
- WinGet manifest prepared and submitted for validation.

See also [earlier v0.3.0rc1 notes](RELEASE_NOTES_0.3.0rc1.md) and the [changelog](CHANGELOG.md).
