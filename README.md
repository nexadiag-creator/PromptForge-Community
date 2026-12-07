# PromptForge

**PromptForge Community** is a free, local-first workspace for structuring, organizing, versioning and reusing prompts.
It creates, organizes, filters and exports prompt text on your machine. It is
code-only: no prompt library is supplied and no LLM provider is called.

- Free and open source (MIT, code only)
- Runs entirely on your machine: no account, no network service, no telemetry
- Nine built-in **LLM labels** (Claude, GPT, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot) organize variants and filters. They are not integrations, qualifications or API connections.
- No inference request, API key or outbound LLM call is made; generated text is provider-neutral
- Ships **without a prompt library**: your library starts empty and you add your own prompts

![PromptForge main window](docs/screenshots/main-window.png)

*Illustrative screenshot using user-created demo prompts. No prompts are bundled with the package.*

## Requirements

- Python 3.11 or 3.12. CI runs 3.12; other versions are not validated.
- Windows: wheel installation and an offscreen GUI smoke check have been reported as successful.
  Linux: CI and Qt offscreen tests. macOS: qualification not demonstrated.
- Internet access is needed to download the package and its dependencies; the installed application works offline.

## Install

### Windows installer (v0.3.0 pre-release)

The [v0.3.0 pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0) provides a Windows installer (`PromptForge-Setup-0.3.0.exe`, **unsigned**, per-user). It is a **pre-release** (not marked latest/stable).

- Download the installer from the v0.3.0 release assets.
- **SmartScreen / signature:** the installer is **not code-signed**. Windows may show a SmartScreen warning; verify the source before running.
- **Verify SHA-256** before running (PowerShell):
  ```powershell
  Get-FileHash .\PromptForge-Setup-0.3.0.exe -Algorithm SHA256
  # Expected: CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2
  ```
- The `promptforge` CLI command is **not added to PATH** by the installer (known limitation; planned for a later version). Use the Start Menu shortcut for the GUI, or run the CLI from the install directory.

**WinGet:** a manifest submission is **in validation** (PR [microsoft/winget-pkgs#499099](https://github.com/microsoft/winget-pkgs/pull/499099)); **not yet indexed/available** via `winget install` until merged.

### Option A - Python wheel/sdist (v0.2.1, current Python package release)

The [v0.2.1 release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.2.1) provides published Python distribution assets (wheel and source distribution). GitHub may also display auto-generated source archives (zip/tar.gz) for the tag; those are repository snapshots, not the Python distribution packages.

After downloading a release asset:

```bash
python -m pip install promptforge-0.2.1-py3-none-any.whl
```

The published v0.2.1 wheel matches tag `v0.2.1` and includes PySide6. Post-release
hardening and GUI guidance fixes merged into `main` are available through Option B.

### Option B - from the public source

Clone the repository and enter the project directory:

```bash
git clone https://github.com/nexadiag-creator/PromptForge-Community.git
cd PromptForge-Community/V0.02.00
```

For the lightweight CLI installation:

```bash
python -m pip install -e .
```

To add the desktop GUI, install the optional extra:

```bash
python -m pip install -e ".[gui]"
```

The GUI extra adds PySide6; it is not required for CLI use. These editable
commands are intended for a local source checkout. The default branch contains
the v0.2.1 Community code plus post-release hardening and GUI guidance fixes.

## Start PromptForge

```bash
promptforge-gui     # desktop application
promptforge --help  # list CLI commands
promptforge interactive  # terminal interface
```

## First run: add your own prompts

The public edition contains **no bundled prompts**. Your library starts empty and
lives in your user data directory (nothing is written inside the installation).

Add prompts in any of these ways:

| Method | Command / action |
|---|---|
| GUI | `+` button, or **Generate** tab (describe your need, pick a level) |
| CLI import | `promptforge import my_prompt.md --category dev` |
| CLI generate | `promptforge generate "Audit a REST API" --save` |
| Manual | drop a JSON file in `<user data dir>/library/prompts/<category>/` |

Replace `<user data dir>` with the path for your platform; the angle brackets are
documentation placeholders, not literal shell syntax.

| Platform | Path |
|---|---|
| Windows | `%APPDATA%\PromptForge` |
| macOS | `~/Library/Application Support/PromptForge` |
| Linux | `~/.local/share/promptforge` |

Override with `PROMPTFORGE_DATA_DIR` if you want your library somewhere else.

![Prompt detail and variables](docs/screenshots/prompt-detail.png)

*Illustrative screenshot using user-created demo prompts. No prompts are bundled with the package.*

## Documentation

- [Changelog](CHANGELOG.md) - changes included in the published releases
- `V0.02.00/README.md` - features and library format
- `V0.02.00/docs/` - user guide, tutorial, generator, development notes

## Feedback and bug reports

Found a bug or have an idea? Please
[open an issue](https://github.com/nexadiag-creator/PromptForge-Community/issues/new/choose).
Bug reports and feature request templates are provided.

For security issues, follow `SECURITY.md` instead of opening a public issue.

## Tests (for contributors)

```bash
cd V0.02.00
python -m pip install -e ".[dev]"
ruff check .
pytest -q
```

On headless Linux, run `QT_QPA_PLATFORM=offscreen pytest -q`; PySide6 also needs
the Qt runtime libraries listed in `.github/workflows/ci.yml`.

## License

Code: MIT - see `LICENSE` at the repository root and `V0.02.00/LICENSE`.
Third-party components: see `V0.02.00/THIRD_PARTY_NOTICES.md` (PySide6/Qt under LGPL/GPL).
The prompt library is user data and is not covered by the code license.
