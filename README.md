# PromptForge Community

**Your prompts. Your workspace. Your control.**

A free, local-first workspace to create, organize, refine, and reuse your own prompts — without an account, subscription, or dependency on an AI provider.

**For developers and teams who reuse prompts** and want a simple local workspace instead of scattered files or cloud lock-in.

- **Local-first:** prompts stay on your machine (no account, no AI-provider API calls).
- **Organize and find:** categories, tags, favorites, search, and prompt variants.
- **Control and portability:** export your prompts; inspect source and SHA-256 checksums before installing.

[![CI](https://github.com/nexadiag-creator/PromptForge-Community/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/nexadiag-creator/PromptForge-Community/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Release](https://img.shields.io/badge/release-v0.3.1%20pre--release-orange)](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.1)

> **PromptForge prepares and organizes prompts. It has no built-in AI-provider integration, does not send prompts to AI providers, and does not generate AI responses.** Provider names are organizational labels only; there are no provider API keys or integrations.

![PromptForge v0.3.0 interface on Windows 10 (synthetic demo data)](docs/screenshots/promptforge-v0.3.0-windows10-real.png)

*Screenshot of the v0.3.0 interface captured with synthetic demo data only. v0.3.1 does not change the layout. No prompts are bundled with the package.*

[Independent Windows 11 QA evidence (tester-measured, requested by the maintainer)](docs/qa/v0.3.1-windows11/README.md).

## Get PromptForge

**Recommended for Windows desktop:** v0.3.1 pre-release Windows installer.  
**Recommended for Python users:** v0.3.1 pre-release wheel. Choose the CLI-only or desktop-GUI setup below.

| Method | Status | Best for | Notes |
|---|---|---|---|
| **Windows installer (v0.3.1 pre-release)** | Available — pre-release | Windows desktop users | Per-user installer; unsigned; SmartScreen warning possible; verify SHA-256 before running. The installer does not add the CLI to PATH. |
| **Python wheel/sdist** | Available | Python users, CLI, GUI, source installs | v0.2.1 is the previous published 0.2.x Python release marked latest on GitHub. v0.3.1 is a GitHub pre-release (not latest). The GUI requires PySide6. |
| **WinGet** | Not yet available | Windows package manager | 0.3.0 submission is under validation ([microsoft/winget-pkgs #499099](https://github.com/microsoft/winget-pkgs/pull/499099)); not indexed/installable through the public WinGet source yet. 0.3.1 WinGet update planned after pre-release validation. |

### Windows installer (v0.3.1 pre-release)

Download [PromptForge-Setup-0.3.1.exe from the v0.3.1 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.1). This is **not a stable/latest release**.

1. Download the installer.
2. Verify its SHA-256 in PowerShell:

   ```powershell
   Get-FileHash .\PromptForge-Setup-0.3.1.exe -Algorithm SHA256
   # Expected: 3D3991320F785D8E1059E2D109D2C588F90EB16445CB56D3745C725BA5ED518E
   ```

3. Run the installer only after verifying the download. Windows may display SmartScreen because the installer is **not code-signed**. Check the source and hash; **if you are unsure, do not run it**.
4. Launch **PromptForge Community** from the Start Menu. Uninstall it through **Settings > Apps**. User data is preserved.

**Known limitation:** the Windows installer does not add the `promptforge` CLI command to PATH.

### Python installation

Use a virtual environment so PromptForge and its dependencies stay isolated from other Python projects. The commands below are for Windows PowerShell and Python 3.12. If you use Python 3.11, replace `-3.12` with `-3.11`.

#### v0.3.1 pre-release — CLI

1. Download `promptforge-0.3.1-py3-none-any.whl` from the [v0.3.1 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.1).
2. Open PowerShell in the folder containing the downloaded wheel.
3. Create and activate a virtual environment, then install the wheel:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   python -m pip install .\promptforge-0.3.1-py3-none-any.whl
   promptforge --help
   ```

The CLI setup does not require PySide6.

#### v0.3.1 pre-release — desktop GUI

Complete the CLI installation steps above in the same activated virtual environment, then install the optional GUI dependency and launch the GUI:

```powershell
python -m pip install "PySide6>=6.6"
promptforge-gui
```

If `promptforge-gui` is not found, try:

```powershell
python -m promptforge.gui
```

**Important:** PySide6 must be installed in the same Python environment as PromptForge. The v0.3.1 wheel installs the GUI launcher, but PySide6 is an optional dependency and is not installed automatically.

#### v0.2.1 — previous published Python release

Download the wheel from the [v0.2.1 release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.2.1), open PowerShell in its folder, and install it in a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .\promptforge-0.2.1-py3-none-any.whl
promptforge-gui
```

The v0.2.1 wheel declares PySide6 as a dependency, unlike the optional GUI dependency in v0.3.1.

#### Verify Python package checksums

For v0.3.1, download the [SHA256SUMS.txt file](https://github.com/nexadiag-creator/PromptForge-Community/releases/download/v0.3.1/SHA256SUMS.txt) from the release assets. From the folder containing the downloaded wheel, run:

```powershell
Get-FileHash .\promptforge-0.3.1-py3-none-any.whl -Algorithm SHA256
```

Compare the result with the matching wheel entry in `SHA256SUMS.txt`. The same file contains hashes for the v0.3.1 source archive and Windows installer.

The v0.2.1 release does not include a separate `SHA256SUMS.txt` asset. Its published hashes are listed in the [v0.2.1 release description](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.2.1).

#### Install from source

Clone the repository, then run these commands from `V0.03.00/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

For the desktop GUI, install the GUI extra instead:

```powershell
python -m pip install -e ".[gui]"
```

### Try it in 2 minutes (synthetic example)

1. **Install** PromptForge using the Windows installer or Python instructions above.
2. **Launch** it:
   - Windows installer: Start Menu -> **PromptForge Community**.
   - Python GUI: promptforge-gui (or python -m promptforge.gui, after installing PySide6 in the same environment).
   - Python CLI: promptforge --help.
3. **Create a test prompt** (no real data needed): click **New prompt**, set title Code review checklist, body Review {{code}} for bugs and suggest fixes., choose any category/function, then save.
4. **Reuse it:** select the prompt, enter a small sample value for code, click **Generate**, then **Copy**. Paste into the AI tool you choose (PromptForge does not send it).
5. **Organize/backup:** add variants/tags, then back up your library. Use native JSON when you need faithful data preservation.

## What is PromptForge?

| PromptForge is | PromptForge is not |
|---|---|
| A local prompt library and workspace | An AI chatbot or response generator |
| A way to structure and reuse your own prompts | An integration with ChatGPT, Claude, Gemini, or another provider |
| Local-first after installation (no account, no built-in cloud service) | A cloud service or account-based application |
| Free and open source (MIT) | A bundled prompt pack — the public package ships without a prompt library |

## Key features

- **Create** — write and structure your own prompts.
- **Organize** — classify by category, function, tags, and target-provider label.
- **Edit** — refine instructions, variants, and notes.
- **Search** — filter and find prompts quickly.
- **Reuse** — copy and adapt prompts for the tool of your choice.
- **Protect** — export, import, and back up your library (native JSON for fidelity; Markdown for readable interchange).

## How it works

1. Create and structure a prompt in your local library.
2. Copy it into the AI tool of your choice. PromptForge does not send it.
3. Save and back up your library locally using export/restore.

## Privacy and local storage

- PromptForge has no account requirement, cloud-sync feature, or built-in LLM-provider integration.
- The public library starts empty. Prompts you create are stored on your machine, outside the installed package.
- **Default data location on Windows:** `%APPDATA%\PromptForge`, unless you configure a custom data directory.
- Backups and exports are written to the location you choose.
- Internet access is needed to download packages and dependencies. The application is designed for local use after installation.

## Compatibility and limits

- **Python:** 3.11 and 3.12 are the documented target versions. Other versions are not validated.
- **Windows:** v0.3.1 pre-release installer available; unsigned. Windows 10 usage has been reported. Windows 11: limited external testing completed by Mohamed Abdessalem Bal ([see QA evidence](docs/qa/v0.3.1-windows11/README.md)); full real-machine qualification is not complete.
- **Not fully qualified:** Windows Sandbox and full administrator-mode qualification. SmartScreen: the installer is unsigned. One external tester on Windows 11 (Chrome download) reported no warning at download and a Microsoft Defender SmartScreen warning at launch, with the publisher shown as unknown and a "Run anyway" option. Single observation, not a full matrix. Verify the SHA-256 before running.
- **Linux:** CI and Qt offscreen tests. The desktop GUI may require system Qt libraries, such as `libegl1` and `libgl1` on Debian/Ubuntu.
- **macOS:** not demonstrated or qualified.
- **Windows installer CLI PATH:** the `promptforge` command is not added to PATH.
- **PyPI:** no publication.

## FAQ

**Is PromptForge free?** Yes. It is MIT-licensed, free, and open source.

**Does it require an account?** No.

**Does it connect to ChatGPT, Claude, Gemini, or other providers?** No. Provider names are organizational labels only. There are no provider API keys or built-in provider integrations, and PromptForge does not send prompts to providers.

**Does it generate AI responses?** No. It manages prompts; you use them in the AI tool of your choice.

**Does it include ready-made prompts?** No. The public Community distribution is code-only. Your library starts empty.

**Where are my prompts stored?** Locally on your machine. The default Windows location is `%APPDATA%\PromptForge`, unless you configured a custom data directory. The library is not stored inside the installed package.

**Does it work offline?** The application is designed for local use after installation. Downloading packages and dependencies requires internet access.

**Is the Windows installer signed?** No. It is unsigned. One external tester on Windows 11 (Chrome download) reported no warning at download and a Microsoft Defender SmartScreen warning at launch, with the publisher shown as unknown and a "Run anyway" option. Single observation, not a full matrix. Verify the SHA-256 before running. If you are unsure, do not run it.

**Is WinGet available?** Not yet. The manifest is under validation ([PR #499099](https://github.com/microsoft/winget-pkgs/pull/499099)); it is not indexed until the submission is merged.

**What is the difference between the Windows installer and Python installation?** The installer is a per-user Windows desktop installation. Python installation uses a wheel, source archive, or source checkout and provides CLI access; the v0.3.1 desktop GUI additionally requires PySide6 in the same environment.

**Can I export and restore my prompt library?** Yes. Native JSON is the fidelity-preserving format; Markdown is intended for readable interchange.

**Does PromptForge version prompts like Git?** No. It stores and organizes prompts and variants; it is not a Git-style version-control system. Use export/backup for snapshots.

**Which versions are supported?** See Compatibility and limits above. Only documented and tested configurations are claimed.

## Documentation and support

- Releases: [v0.3.1 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.1) · [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0) · [v0.2.1](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.2.1)
- v0.3.1 notes: [RELEASE_NOTES_0.3.1.md](V0.03.00/RELEASE_NOTES_0.3.1.md)
- v0.3.0 notes: [RELEASE_NOTES_0.3.0.md](V0.03.00/RELEASE_NOTES_0.3.0.md)
- Version documentation: [V0.03.00/README.md](V0.03.00/README.md) · [CHANGELOG](V0.03.00/CHANGELOG.md)
- Issues: [GitHub Issues](https://github.com/nexadiag-creator/PromptForge-Community/issues)
- Security: [SECURITY.md](SECURITY.md) · [Contributing](CONTRIBUTING.md)

## License

[MIT](LICENSE). Third-party notices: [THIRD_PARTY_NOTICES.md](V0.03.00/THIRD_PARTY_NOTICES.md).

## Support PromptForge

PromptForge is free and open-source. If you find it useful and would like to support its continued development, you can do so voluntarily on Ko-fi.

[Support PromptForge on Ko-fi](https://ko-fi.com/nexadiag)

Support is entirely optional. PromptForge remains free, and no features are locked behind donations.
