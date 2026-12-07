# PromptForge v0.3.0rc1 (published pre-release)

> **v0.3.0rc1 is a published GitHub pre-release, not a stable release.** The stable `0.3.0` release remains unqualified and unpublished. The candidate is maintained independently in `V0.03.00/`; released `v0.2.1`, `main` and the historical RC1 tag remain unchanged.

**Local Prompt Engineering Toolkit** — create, organize, filter and export your own prompt text by category, function and LLM label. No provider is called.

## Installation

Install the wheel asset attached to the [v0.3.0rc1 GitHub pre-release](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.3.0rc1):

```powershell
py -m pip install .\promptforge-0.3.0rc1-py3-none-any.whl
promptforge --help
promptforge-gui
```

The runtime/CLI dependencies are installed with the wheel. The desktop GUI uses the optional PySide6 dependency; if it is not already available, install the GUI extra from a source checkout:

```powershell
py -m pip install ".[gui]"
```

## Project guarantees and limits

- Free, local-first, no account, no mandatory remote service.
- LLM names are organizational labels only; PromptForge does not call providers.
- The public Community distribution is code-only and contains no bundled private prompt library.
- The first-run library is empty. User prompts are stored outside the installed package.
- Native JSON is the fidelity-preserving backup/import format. Markdown is readable interchange, not a lossless backup.
- File locking is best-effort advisory; do not interpret it as full multi-process transaction isolation.

## Qualification status

RC1 has reported local automated test/build evidence and the user confirmed installation plus GUI startup on Windows 10. That does not establish exhaustive physical GUI workflows, Windows 11 compatibility, DPI 125%/150%, installer/signature qualification or stable-release readiness.

See:
- `RELEASE_NOTES_0.3.0rc1.md`
- `PROMPTFORGE_V030_RELEASE_READINESS.md`
- `PROMPTFORGE_V030_QUALIFICATION_REPORT.md`
- `ARCHITECTURE_DATA_INTEGRITY.md`

## Privacy for qualification

Use only disposable synthetic data roots. Never use or inspect the user's real `%APPDATA%\PromptForge` data or private prompt library in tests, screenshots, builds or public artifacts.
