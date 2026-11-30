# PromptForge

**PromptForge Community** is a free, local-first prompt engineering toolkit.
Browse, filter and generate AI prompts by **category**, **function** and **LLM**.

- Free and open source (MIT, code only)
- Runs entirely on your machine: no account, no network service, no telemetry
- Creates prompts for LLM targets you already use (Claude, GPT, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot); no provider is called
- Ships **without a prompt library**: you start from an empty library and add your own prompts

![PromptForge main window](docs/screenshots/main-window.png)

## Requirements

- Python 3.11 or newer
- Windows, macOS or Linux
- Internet access only to download the package (the app itself works offline)

## Install

### Option A — from a release (recommended)

1. Download `promptforge-0.2.0-py3-none-any.whl` from the
   [latest release](https://github.com/nexadiag-creator/PromptForge-Community/releases/latest).
2. Install it:

```bash
pip install promptforge-0.2.0-py3-none-any.whl
```

### Option B — from source

```bash
git clone https://github.com/nexadiag-creator/PromptForge-Community.git
cd PromptForge-Community/V0.02.00
pip install .
```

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

Where is my data directory?

| Platform | Path |
|---|---|
| Windows | `%APPDATA%\PromptForge` |
| macOS | `~/Library/Application Support/PromptForge` |
| Linux | `~/.local/share/promptforge` |

Override with `PROMPTFORGE_DATA_DIR` if you want your library somewhere else.

![Prompt detail and variables](docs/screenshots/prompt-detail.png)

## Documentation

- `V0.02.00/README.md` — features and library format
- `V0.02.00/docs/` — user guide, tutorial, generator, development notes

## Feedback and bug reports

Found a bug or have an idea? Please
[open an issue](https://github.com/nexadiag-creator/PromptForge-Community/issues/new/choose).
Bug reports and feature requests templates are provided.

For security issues, follow `SECURITY.md` instead of opening a public issue.

## Tests (for contributors)

```bash
cd V0.02.00
pip install -e ".[dev]"
ruff check .
pytest -q
```

## License

Code: MIT — see `V0.02.00/LICENSE`.
Third-party components: see `V0.02.00/THIRD_PARTY_NOTICES.md` (PySide6/Qt under LGPL/GPL).
The prompt library is user data and is not covered by the code license.