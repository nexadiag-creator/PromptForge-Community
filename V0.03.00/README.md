# PromptForge v0.3.1 - GitHub pre-release

> **Release status:** v0.3.1 is a GitHub pre-release, not a stable/latest release. It is published from tag `v0.3.1` (commit `ff39d04`). The Windows installer is unsigned. Its SHA-256 is `3D3991320F785D8E1059E2D109D2C588F90EB16445CB56D3745C725BA5ED518E`. v0.3.0 remains a previous pre-release; v0.2.1 remains the previous published Python wheel/sdist release line marked latest on GitHub. There is no PyPI publication.

**Local prompt-management toolkit** - create, organize, filter, refine, and export your own prompt text by category, function, and provider label. Provider labels are organizational only; PromptForge has no built-in provider integration.

## Installation - Windows installer

Download `PromptForge-Setup-0.3.1.exe` from the [v0.3.1 GitHub pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.1). The installer is per-user and **unsigned**.

Verify the installer before running it:

```powershell
Get-FileHash .\PromptForge-Setup-0.3.1.exe -Algorithm SHA256
# Expected: 3D3991320F785D8E1059E2D109D2C588F90EB16445CB56D3745C725BA5ED518E
```

Windows may show SmartScreen because the installer is unsigned. Verify the source and hash first; if you are unsure, do not run it. The installer does not add the `promptforge` CLI command to PATH.

WinGet 0.3.0 manifest submission [#499099](https://github.com/microsoft/winget-pkgs/pull/499099) is under validation and is **not yet indexed or available** through the public WinGet source. 0.3.1 WinGet update is planned after published asset validation.

## Installation - Python wheel

The wheel and source archive are attached to the [v0.3.1 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.1). There is no PyPI publication.

### CLI-only installation (Windows PowerShell)

Download `promptforge-0.3.1-py3-none-any.whl`, open PowerShell in its download folder, and create an isolated Python environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .\promptforge-0.3.1-py3-none-any.whl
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

Download [SHA256SUMS.txt](https://github.com/nexadiag-creator/PromptForge-Community/releases/download/v0.3.1/SHA256SUMS.txt) from the release assets. It contains the SHA-256 hashes for the v0.3.1 wheel, source archive, and Windows installer.

For example, to calculate the downloaded wheel hash in PowerShell:

```powershell
Get-FileHash .\promptforge-0.3.1-py3-none-any.whl -Algorithm SHA256
```

Compare the result with the matching entry in `SHA256SUMS.txt` before installing.

## Project behavior and limits

- Free and local-first; no account or mandatory remote service.
- Provider names are organizational labels only. PromptForge has no built-in LLM-provider integration and does not send prompts to providers.
- The public Community distribution is code-only and contains no bundled private prompt library.
- The first-run library is empty. User prompts are stored outside the installed package.
- Native JSON is the fidelity-preserving backup/import format. Markdown is readable interchange, not a lossless backup.
- File locking is best-effort advisory; it is not full multi-process transaction isolation.

## Qualification status (2026-12-08)

v0.3.1 is published as a **GitHub pre-release**, not stable/latest.

Reported evidence includes Linux and Windows CI success (8/8 jobs per run, 2 runs) on PR #14 and on `main` after merge, local automated installer qualification (silent install, CLI version/redirection, first-prompt CLI creation, GUI offscreen smoke, upgrade over v0.3.0 preserving isolated data and same ARP key, silent uninstall preserving isolated data), and manual owner qualification.

**Not tested or not claimed:** Windows Sandbox, full administrator/enterprise qualification, full DPI scaling certification at 125%/150%, Authenticode signing, macOS/Linux packaging, and PyPI publication. SmartScreen: the installer is unsigned. One external tester on Windows 11 (Chrome download) reported no warning at download and a Microsoft Defender SmartScreen warning at launch, with the publisher shown as unknown and a "Run anyway" option. Single observation, not a full matrix. Verify the SHA-256 before running. WinGet 0.3.1 is not available.

See:
- [v0.3.1 release notes](RELEASE_NOTES_0.3.1.md)
- [v0.3.0 release notes](RELEASE_NOTES_0.3.0.md)
- [Earlier v0.3.0rc1 release notes](RELEASE_NOTES_0.3.0rc1.md)
- [Release readiness and history](PROMPTFORGE_V030_RELEASE_READINESS.md)

## Known issues (v0.3.0)

- **Empty library / first prompt (GUI):** in an empty library (no categories), opening “New Prompt” could leave the “New Category…” name field hidden, so the first prompt could not be saved. **Workaround (verified):** create a first prompt via CLI, e.g. `promptforge generate "..." --save --category dev --function general --llm claude`, then open/edit it in the GUI. Fixed in 0.3.1.
- **CLI Rich markup in prompt fields:** prompt text/fields containing Rich markup-like tokens (e.g. `[/]`, `[bold]`) could cause CLI rendering errors (MarkupError) in commands such as `list`/`show`/`search`. **Workaround:** no verified workaround (avoid markup-like tokens in fields). Fixed in 0.3.1.
- **CLI redirected output on Windows (encoding):** when redirecting CLI output (`>`, `| Out-File`) on Windows consoles/code pages such as cp1252/cp1256, Unicode output could raise `UnicodeEncodeError`. **Workaround:** no verified reliable workaround. Fixed in 0.3.1.
- **Unicode search normalization:** some non-Latin search queries (e.g. Arabic) could be normalized to an empty query and return all prompts. **Workaround:** no verified workaround. Fixed in 0.3.1.

## Privacy during qualification

Use only disposable synthetic data roots. Never use or inspect a user's real `%APPDATA%\PromptForge` data or private prompt library in tests, screenshots, builds, or public artifacts.
