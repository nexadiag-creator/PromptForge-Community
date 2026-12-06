# PromptForge v0.3.0rc1 (candidate)

> **v0.3.0rc1 (release candidate, not published).** Independent `V0.03.00/` candidate; released **v0.2.1 remains unchanged** (tag/`main` untouched). Package metadata is bumped to `0.3.0rc1` for candidate qualification. Includes data-integrity policy + native JSON + backup/restoration + safe GUI/CLI; see `ARCHITECTURE_DATA_INTEGRITY.md`, `GUI_CLI_MATRIX.md`, `NATIVE_JSON_SCHEMA.md`, `PROMPTFORGE_V030_RELEASE_READINESS.md`. Windows 10 visual validation reported on a local controlled build; Windows 11 / DPI 125-150% / native installer / Authenticode remain NOT TESTED or NOT PROVEN.

**Local Prompt Engineering Toolkit** — create, organize, filter and export your own prompt text by **category**, **function** and **LLM label**. No provider is called.

```
  ╔══════════════════════════════════════════════════════════╗
  ║  ◆ PromptForge  v0.3.0rc1 Empty library · 9 LLM labels ║
  ║  Free · Local-first · Code-only · No account required ║
  ╚══════════════════════════════════════════════════════════╝
```

---

## Screenshot (real app window, v0.3.0rc1)

![PromptForge v0.3.0rc1 on Windows 10](assets/promptforge-v0.3.0rc1-windows10.png)

_Captured from the actual PromptForge v0.3.0rc1 desktop window (real execution, not a mockup) launched from the rc1 wheel in an isolated temp environment with synthetic demo data only. No personal prompts and no `%APPDATA%\PromptForge` data were used._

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

### Language (FR / EN)
The interface is localized (French by default, English available). Switch with
`promptforge lang en` (or `fr`); the preference is stored in the user config
directory. GUI labels follow the configured language.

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
V0.03.00/
├── src/promptforge/          # Python package
│   ├── gui.py                # PySide6 desktop application
│   ├── cli.py                # Terminal interface
│   ├── core/
│   │   ├── models.py         # Data models (Prompt, Category, LLMVariant)
│   │   ├── integrity.py      # Atomic write, advisory lock, backup, SHA256
│   │   ├── native_json.py    # Versioned lossless JSON schema
│   │   └── library.py        # Library engine (load, filter, import/export)
│   └── assets/library/       # Empty in the public code-only edition
├── pyproject.toml            # Package metadata
└── tests/                    # Test suite
```

## Data-loss safeguards (v0.3.0-dev)

The guiding rule is **no silent data loss**. Creation, edit, rename, import,
delete, export, migration, backup and restore refuse to overwrite an existing
prompt unless the caller/user explicitly asks for it.

| Scenario | Current behavior |
|---|---|
| Import a file whose id already exists | Refused before any write; original unchanged (`import_markdown`, CLI `import`) |
| Rename a prompt onto another prompt's id | Refused; editor shows an explicit "Duplicate ID" message; the other prompt is untouched |
| Identifier `con` (or `nul`, `aux`, `com1`, `lpt1`, `prn`, any case/extension) | Rejected by validation; generator avoids reserved ids |
| Hand-edited `"title": 123` | Rejected at load, reported in `promptforge validate` / GUI status; no crash |
| Variant key `"Claude"` (uppercase) | Rejected at load with an explicit error |
| Export to an existing target file | Refused by default; `--overwrite` is explicit |
| Corrupt `favorites.json` | Reported; never silently rewritten |

> **Honest limits:** the lock is best-effort advisory, not full inter-process
> transactional atomicity. Markdown import/export is readable but **not** a
> lossless backup; use native JSON. GUI import (Markdown + native JSON) **is**
> available (Data ▸ Import) and covered by offscreen tests; physical
> Windows 10/11 and minimum-Qt qualification remain to be done — see
> `PROMPTFORGE_V030_QUALIFICATION_REPORT.md` and
> `PROMPTFORGE_V030_RELEASE_READINESS.md`.

### French / accented input — handled

- Generated prompt ids and categories are **accent-folded to ASCII slugs**
  (`Réviser le code déployé` → id `reviser_le_code_deploye`);
  generated titles drop stop words and accents accordingly.
- Search, filters and generator keyword matching are **accent- and
  case-insensitive** (typing `rediger` finds `Rédiger`).
- Import from a hand-written markdown folder named `Développement` is accepted
  (category folded to `developpement`); user-authored library identifiers
  remain strict ASCII slugs.
- Generated prompts now instruct the LLM to **answer in the language of the
  task description**.

### Known size and fidelity limits

- Prompt payloads are capped at **2 MiB** on save **and** on load; a larger
  prompt is refused with an explicit error instead of being silently dropped.
- Markdown export → import keeps title, description, prompt, notes, system
  prompt and expected result in their own fields; it is still a readable format,
  not a full native backup (see honest limits above).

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

Run tests from `V0.03.00` with `pytest tests/ -v` (use `QT_QPA_PLATFORM=offscreen` on
headless systems). Add your own prompts through the application or CLI; user data stays
outside the installed package. Set `PROMPTFORGE_DATA_DIR` to isolate a library,
`PROMPTFORGE_BACKUP_DIR` to isolate backups (both are separate from the program).
The test suite forces disposable data/config/cache/backup roots via
`tests/conftest.py`: running tests never reads or writes the real personal library.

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
