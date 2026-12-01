# PromptForge v0.2.1

**Local Prompt Engineering Toolkit** — create, organize, filter and export your own prompt text by **category**, **function** and **LLM label**. No provider is called.

```
  ╔══════════════════════════════════════════════════════════╗
  ║  ◆ PromptForge  v0.2.1   Empty library · 9 LLM labels ║
  ║  Free · Local-first · Code-only · No account required ║
  ╚══════════════════════════════════════════════════════════╝
```

---

## Features

### Multi-Dimensional Organization
| Dimension | Description |
|-----------|-------------|
| **Category** | Generator-suggested and filter values: Architecture, Dev, Review, Security, Business, Workflow, Session, Database, GSM, Meta, DevOps, Quality, Testing, Performance, Observability |
| **Function** | Generator-suggested and filter values: Audit, Review, Refactor, Generate, Debug, Plan, Design, Secure, Analyze, Optimize, Test, Deploy, Document, Migrate, Monitor, Research, Configure |
| **LLM** | Built-in labels (no provider integration): Claude, GPT, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot |

> **No provider integration:** these values are labels for organizing and filtering your own text. PromptForge makes no API call, requires no key and does not qualify a provider.

### Cross-Filtering
Combine any dimension to find the perfect prompt. Filter by **category × function × LLM** simultaneously.

### Generator Hints
The local generator recognizes `research` and `configure` alongside the other
built-in functions, so descriptions such as “research market evidence” suggest
the matching function. Functions that are not built in are preserved as-is when
editing or re-saving user prompts instead of being silently replaced.

### Variable Injection
Prompts with `{{PLACEHOLDERS}}` are detected automatically. Fill them in the GUI to generate a tailored prompt.

### Favorites System
Star your most-used prompts for quick access. Persisted across sessions.

### Export
Export any prompt as a Markdown or Text file with one click.

---

## Quick Start

```bash
# Install (from a release wheel or from source)
pip install .

# Launch GUI
promptforge-gui

# List CLI commands
promptforge --help

# Or start the interactive terminal mode
promptforge interactive
```

> **First run:** the public edition ships **no bundled prompts**. Your library starts
> empty; add prompts from the GUI (`+` / Generate tab), with `promptforge import`, or by
> dropping JSON files in your user data directory (see `docs/development.md`).

### GUI Mode
```bash
promptforge-gui
```
Browse by category sidebar → filter by LLM/function → select a prompt → fill variables → generate → copy/export.

### CLI Mode
```bash
promptforge interactive
```
Interactive terminal: choose LLM → function → category → prompt → fill variables → see generated prompt.
Use `promptforge --help` to list the non-interactive commands.

---

## Project Structure

```
V0.02.00/
├── src/promptforge/          # Python package
│   ├── gui.py                # PySide6 desktop application
│   ├── cli.py                # Terminal interface
│   ├── core/
│   │   ├── models.py         # Data models (Prompt, Category, LLMVariant)
│   │   └── library.py        # Library engine (load, filter, search, import/export)
│   └── assets/library/       # Empty in the public code-only edition
├── pyproject.toml            # Package metadata
└── tests/                    # Test suite (results are recorded in the pre-launch report)
```

### Library Format

Each prompt is a JSON file with LLM-specific variants:

```json
{
  "id": "code_review",
  "title": "Code Review — Staff Engineer Level",
  "category": "review",
  "function": "review",
  "tags": ["code-review", "staff-level", "quality"],
  "variants": {
    "claude": { "llm": "claude", "prompt": "You are a staff engineer..." },
    "gpt":    { "llm": "gpt",    "prompt": "You are a senior..." },
    "gemini": { "llm": "gemini", "prompt": "You are a helpful..." },
    "mistral": { "llm": "mistral", "prompt": "You are an expert..." }
  }
}
```

---

## Library Contents

The public Community edition is **code-only**: it ships with no prompt JSON files and no
bundled category manifest. A new installation starts with an empty user library. Categories
are created as you add prompts, and the generator can suggest a category from the description.
No library statistics are supplied; `promptforge stats` reports only prompts in your local user library.

**Built-in LLM labels:** Claude, GPT, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot. These strings organize variants; no provider is contacted and no compatibility is claimed.

---

## Development

Run tests from `V0.02.00` with `pytest tests/ -v` (use `QT_QPA_PLATFORM=offscreen` on
headless Linux). Add your own prompts through the application or CLI; user data stays
outside the installed package.

## Architecture

```
User (GUI or CLI)
  │
  ▼
PromptLibrary (core/library.py)
  │  - load JSON prompts
  │  - filter by category/function/LLM
  │  - search
  │  - detect/inject variables
  ▼
user data directory / library / prompts (user-managed JSON files; not bundled)
```

---

## License

MIT License — see `LICENSE`.  
Third-party components (PySide6/Qt) are distributed under their own licenses; see `THIRD_PARTY_NOTICES.md`.  
User-created prompt libraries are user data and are not included in the public code-only distribution or covered by the code license.
