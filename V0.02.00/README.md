# PromptForge V0.02.00

**Professional Prompt Engineering Toolkit** — Browse, filter, and generate AI prompts organized by **category**, **function**, and **LLM**.

```
  ╔══════════════════════════════════════════════════════════╗
  ║  ◆ PromptForge  v0.2.0   Empty library · 9 LLM targets ║
  ║  Code-only distribution · 9 LLM providers · 51 tests (3 skipped) ║
  ╚══════════════════════════════════════════════════════════╝
```

---

## Features

### Multi-Dimensional Organization
| Dimension | Description |
|-----------|-------------|
| **Category** | Domain: Architecture, Dev, Review, Security, Business, Workflow, Session, Database, GSM, Meta, DevOps, Quality, Testing, Performance, Observability |
| **Function** | Purpose: Audit, Review, Refactor, Generate, Debug, Plan, Design, Secure, Analyze, Test |
| **LLM** | Target AI: Claude, GPT-4, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras |

### Cross-Filtering
Combine any dimension to find the perfect prompt. Filter by **category × function × LLM** simultaneously.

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

# Or use CLI
promptforge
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
promptforge
```
Interactive terminal: choose LLM → function → category → prompt → fill variables → see generated prompt.

---

## Project Structure

```
V0.02.00/
├── src/promptforge/          # Python package
│   ├── gui.py                # PySide6 desktop application
│   ├── cli.py                # Terminal interface
│   ├── core/
│   │   ├── models.py         # Data models (Prompt, Category, LLMVariant)
│   │   └── library.py        # Library engine (load, filter, search, migrate)
│   └── assets/library/       # Prompt library (JSON format; source tree; excluded from code-only distributions)
│       ├── categories.json   # Category definitions
│       └── prompts/          # Prompts organized by category
├── pyproject.toml            # Package metadata
└── tests/                    # Test suite (51 passed, 3 skipped in code-only distribution)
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
Prompt counts from private development libraries do not describe this public release.

**Supported LLM targets:** Claude, GPT, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot

---

## Development

```bash
# Run tests
pytest tests/ -v

# The historical private prompt corpus and its migration scripts are not distributed.
# Add your own prompts through the application or CLI.
```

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
Prompt library contents (86 prompts) are not part of the code license and are not redistributed in code-only distributions.
