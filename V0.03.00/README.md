# PromptForge v0.3.0 — GitHub pre-release

> **Release status:** v0.3.0 is a GitHub pre-release, not a stable/latest release. It is published from tag `v0.3.0` (tagged commit `8b11b19`). The Windows installer is unsigned. Its SHA-256 is `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`. v0.2.1 remains the previous published Python wheel/sdist release line. There is no PyPI publication.

**Local prompt-management toolkit** — create, organize, filter, refine, and export your own prompt text by category, function, and provider label. Provider labels are organizational only; PromptForge has no built-in provider integration.

## Installation — Windows installer

Download `PromptForge-Setup-0.3.0.exe` from the [v0.3.0 GitHub pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0). The installer is per-user and **unsigned**.

Verify the installer before running it:

```powershell
Get-FileHash .\PromptForge-Setup-0.3.0.exe -Algorithm SHA256
# Expected: CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2
```

Windows may show SmartScreen because the installer is unsigned. Verify the source and hash first; if you are unsure, do not run it. The installer does not add the `promptforge` CLI command to PATH.

WinGet submission [#499099](https://github.com/microsoft/winget-pkgs/pull/499099) is under validation and is **not yet indexed or available** through the public WinGet source.

## Installation — Python wheel

The wheel and source archive are attached to the [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0). There is no PyPI publication.

### CLI-only installation (Windows PowerShell)

Download `promptforge-0.3.0-py3-none-any.whl`, open PowerShell in its download folder, and create an isolated Python environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .\promptforge-0.3.0-py3-none-any.whl
promptforge --help
```

Use Python 3.11 by replacing `-3.12` with `-3.11`.

The wheel installs the runtime/CLI dependencies. **PySide6 is optional and is not installed automatically.** The `promptforge-gui` launcher is installed with the package, but the GUI needs PySide6 to run.

### Desktop GUI installation

After the CLI installation above, keep the same virtual environment activated and install PySide6:

```powershell
python -m pip install "PySide6>=6.6"
promptforge-gui
```

If the launcher is not found, try:

```powershell
python -m promptforge.gui
```

Do not install PySide6 into a different Python environment. The GUI and PromptForge must use the same environment.

### Install from a source checkout

From the repository root:

```powershell
cd V0.03.00
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

For the desktop GUI, install the optional GUI extra:

```powershell
python -m pip install -e ".[gui]"
```

## Package checksums

Download [SHA256SUMS.txt](https://github.com/nexadiag-creator/PromptForge-Community/releases/download/v0.3.0/SHA256SUMS.txt) from the release assets. It contains the SHA-256 hashes for the v0.3.0 wheel, source archive, and Windows installer.

For example, to calculate the downloaded wheel hash in PowerShell:

```powershell
Get-FileHash .\promptforge-0.3.0-py3-none-any.whl -Algorithm SHA256
```

Compare the result with the matching entry in `SHA256SUMS.txt` before installing.

## Project behavior and limits

- Free and local-first; no account or mandatory remote service.
- Provider names are organizational labels only. PromptForge has no built-in LLM-provider integration and does not send prompts to providers.
- The public Community distribution is code-only and contains no bundled private prompt library.
- The first-run library is empty. User prompts are stored outside the installed package.
- Native JSON is the fidelity-preserving backup/import format. Markdown is readable interchange, not a lossless backup.
- File locking is best-effort advisory; it is not full multi-process transaction isolation.

## Qualification status (2026-12-07)

v0.3.0 is published as a **GitHub pre-release**, not stable/latest.

Reported evidence includes Linux and Windows CI success, a local Windows install/GUI smoke test, a local `winget install --manifest` test (hash verified and ARP ProductCode matched), and a local Defender scan with no detection.

**Not tested or not claimed:** Windows 11, SmartScreen behavior during browser download, Windows Sandbox, full administrator-mode qualification, DPI scaling at 125%/150%, Authenticode signing, and PyPI publication. The WinGet submission remains under validation and is not indexed.

See:
- [Release notes](RELEASE_NOTES_0.3.0.md)
- [Earlier v0.3.0rc1 release notes](RELEASE_NOTES_0.3.0rc1.md)
- [Release readiness and history](PROMPTFORGE_V030_RELEASE_READINESS.md)
- [Historical qualification report](PROMPTFORGE_V030_QUALIFICATION_REPORT.md)
- [Architecture and data integrity](ARCHITECTURE_DATA_INTEGRITY.md)

## Privacy during qualification

Use only disposable synthetic data roots. Never use or inspect a user's real `%APPDATA%\PromptForge` data or private prompt library in tests, screenshots, builds, or public artifacts.
