# PromptForge Community

**Your prompts. Your workspace. Your control.**

A free, local-first workspace to create, organize, refine, and reuse your prompts — without an account, subscription, or dependency on an AI provider.

[![CI](https://github.com/nexadiag-creator/PromptForge-Community/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/nexadiag-creator/PromptForge-Community/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Release](https://img.shields.io/badge/release-v0.3.0%20pre--release-orange)](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0)

> **PromptForge prepares and organizes prompts. It does not connect to AI providers, send prompts to external services, or generate AI responses.** AI provider labels are organizational only (no API keys, no integrations).

![PromptForge v0.3.0 on Windows 10](docs/screenshots/promptforge-v0.3.0-windows10-real.png)

*Screenshot captured with synthetic demo data only. No prompts are bundled with the package.*

## Get PromptForge

| Method | Status | Best for | Notes |
|---|---|---|---|
| **Windows installer (v0.3.0 pre-release)** | Available (pre-release) | Windows desktop users | Per-user installer, **unsigned** (SmartScreen warning possible), SHA-256 verification required. CLI not added to PATH. |
| **Python (wheel/sdist)** | Available | Python users / CLI / source installs | v0.2.1 is the published Python release; v0.3.0 wheel/sdist is available as a pre-release asset. GUI requires `.[gui]` (PySide6). |
| **WinGet** | **Not yet available** | Windows package manager | Submission in validation ([microsoft/winget-pkgs #499099](https://github.com/microsoft/winget-pkgs/pull/499099)). Not indexed until merged. |

### Windows installer (v0.3.0 pre-release)

Download `PromptForge-Setup-0.3.0.exe` from the [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0) (**not marked latest/stable**).

1. Download the installer.
2. Verify SHA-256 (PowerShell):
   ```powershell
   Get-FileHash .\PromptForge-Setup-0.3.0.exe -Algorithm SHA256
   # Expected: CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2
   ```
3. Run the installer (per-user). Windows may show SmartScreen because the installer is **not code-signed**.
4. Launch from the Start Menu (“PromptForge Community”). Uninstall via **Settings > Apps** (user data is preserved).

Known limitation: the `promptforge` CLI is **not added to PATH** by the installer (planned for a later version).

### Python installation

**v0.2.1 (published Python release):** download the `.whl` (or `.tar.gz`) from the [v0.2.1 release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.2.1) into a folder, then run from that folder (GitHub “Source code” auto-archives are not the Python distribution packages):

```bash
python -m pip install ./promptforge-0.2.1-py3-none-any.whl
```

**v0.3.0 (pre-release wheel/sdist):** download the `.whl` (or `.tar.gz`) from the [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0) into a folder, then run from that folder:

```bash
python -m pip install ./promptforge-0.3.0-py3-none-any.whl
```

**Python desktop GUI:** the wheel installs the CLI, while the GUI needs the optional PySide6 dependency. After installing the wheel, install it with `python -m pip install "PySide6>=6.6"`, then launch with `promptforge-gui`.

From source (clone this repo, then use `V0.03.00/`):

```bash
git clone https://github.com/nexadiag-creator/PromptForge-Community.git
cd PromptForge-Community/V0.03.00
python -m pip install -e .          # CLI
python -m pip install -e ".[gui]"   # Desktop GUI (adds PySide6)
```

## Quick start

1. **Install** PromptForge (Windows installer or Python wheel).
2. **Launch** it:
   - Windows installer: Start Menu → **PromptForge Community**.
   - Python (GUI): `promptforge-gui`
   - Python (CLI): `promptforge --help`
3. **Create your first prompt** (the library starts empty).
4. **Organize** it with category/function/tags and a provider label (label only, no connection).
5. **Copy/use** the prompt in the AI tool of your choice.
6. **Back up** your library (native JSON export for fidelity).

## What is PromptForge?

| PromptForge is | PromptForge is not |
|---|---|
| A local prompt library/workspace | An AI chatbot or response generator |
| A way to structure and reuse your own prompts | A connection to ChatGPT/Claude/Gemini/etc. |
| Offline-friendly after install | A cloud service or account-based app |
| Free and open source (MIT) | A bundled prompt pack (ships empty) |

## Key features

- **Create** — write and structure your own prompts.
- **Organize** — classify by category, function, tags, and target LLM label.
- **Edit** — refine instructions, variants, and notes.
- **Search** — filter and find prompts quickly.
- **Reuse** — copy/adapt prompts for the tool of your choice.
- **Protect** — export/import/backup your library (native JSON for fidelity; Markdown for readable interchange).

## How it works

1. **Create & structure** a prompt in your local library.
2. **Copy & use** it in the AI tool of your choice (PromptForge does not send it).
3. **Save & back up** your library locally (export/restore when needed).

## Privacy & local storage

- Runs locally; no account, no telemetry, no LLM API calls.
- Your library starts empty. Prompts you create are stored on your machine (outside the installed package; default app-data location such as `%APPDATA%\PromptForge` on Windows, or configured data dirs).
- Internet is only needed to download packages/dependencies; the app works offline after installation.

## Compatibility & limits

- **Python:** 3.11 / 3.12 (CI runs 3.12). Other versions not validated.
- **Windows:** installer v0.3.0 pre-release available (unsigned). Windows 10 usage reported; Windows 11 / SmartScreen (browser download) / Windows Sandbox / full admin qualification not fully tested.
- **Linux:** CI + Qt offscreen tests. **macOS:** not demonstrated.
- **CLI PATH (Windows installer):** `promptforge` CLI not added to PATH (known limitation).
- **No PyPI publication.**

## FAQ

**Is PromptForge free?** Yes. MIT licensed, free and open source.

**Does it require an account?** No.

**Does it connect to ChatGPT, Claude, Gemini, etc.?** No. Provider names are labels for organization only. No API keys, no connections, no prompts sent.

**Does it generate AI responses?** No. It helps you manage prompts; you use them in the AI tool of your choice.

**Does it include ready-made prompts?** No. The community distribution ships code only; your library starts empty.

**Where are my prompts stored?** Locally on your machine (app-data directory by default). They are not stored in the installed package.

**Does it work offline?** Yes, after installation.

**Is the Windows installer signed?** No. It is unsigned; SmartScreen may warn. Verify the SHA-256 before running.

**Is WinGet available?** Not yet. The manifest is in validation ([PR #499099](https://github.com/microsoft/winget-pkgs/pull/499099)); not indexed until merged.

**What is the difference between the Windows installer and Python installation?** The installer is a per-user Windows desktop install (pre-release, unsigned). Python install uses wheel/sdist/source and can provide CLI/GUI depending on extras.

**Can I export and restore my prompt library?** Yes (native JSON for fidelity; Markdown for readable interchange; backup/restore supported).

**Does PromptForge version prompts like Git?** No. It stores and organizes your prompts and variants; it is not a Git-style version control system. Use export/backup for snapshots.

**Which versions are supported?** See Compatibility & limits above. Only documented/tested configurations are claimed.

## Documentation & support

- Releases: [v0.3.0 (pre-release)](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0) · [v0.2.1](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.2.1)
- v0.3.0 notes: [`V0.03.00/RELEASE_NOTES_0.3.0.md`](V0.03.00/RELEASE_NOTES_0.3.0.md)
- Source/docs: [`V0.03.00/README.md`](V0.03.00/README.md) · [CHANGELOG](V0.03.00/CHANGELOG.md)
- Issues: [GitHub Issues](https://github.com/nexadiag-creator/PromptForge-Community/issues)
- Security: [SECURITY.md](SECURITY.md) · Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)

## License

[MIT](LICENSE). Third-party notices: [`V0.03.00/THIRD_PARTY_NOTICES.md`](V0.03.00/THIRD_PARTY_NOTICES.md).
