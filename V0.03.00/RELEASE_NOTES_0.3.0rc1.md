# PromptForge 0.3.0rc1 — Release Notes

## Publication status
- This document describes the **published public pre-release** `v0.3.0rc1`.
- Git tag: `v0.3.0rc1`.
- GitHub release: published as a **pre-release**, not the stable/latest release.
- Stable release `0.3.0`, PyPI publication, WinGet submission and installer distribution are not authorized or qualified by this pre-release.

## Scope
- Local-first prompt library; no LLM provider is called, no account or cloud sync is required.
- Data-integrity safeguards for save, rename, import/export, backup and validation.
- Windows desktop GUI and CLI; GUI requires the optional `gui` dependency extra.

## Installation
- CLI/runtime: `python -m pip install promptforge-0.3.0rc1-py3-none-any.whl`
- GUI extra when installing from source: `python -m pip install ".[gui]"`
- Launch the desktop interface with `promptforge-gui` or `python -m promptforge.gui`.
- Launch the CLI with `promptforge --help`.

## Validation evidence reported for the RC1 build
The following results were reported from isolated local validation of the candidate:
- Ruff: PASS
- mypy --strict: PASS (23 source files)
- pytest: 262 passed, 4 skipped, 0 failed
- Coverage: 76.12% (gate >=70%)
- Wheel and sdist build: PASS; twine check: PASS
- Clean virtualenv install, CLI smoke, GUI import/offscreen and uninstall: PASS
- Synthetic migration from public v0.2.1 wheel to rc1 wheel using temporary data: PASS

These are **reported local results**, not a claim that the GitHub Actions workflow at this tag validated the same candidate. The repository CI configuration is being corrected on a separate remediation branch.

## Known limits / NOT PROVEN
- Windows 10: user confirmed the RC1 wheel installed and the GUI launched on their machine. This does not establish exhaustive GUI workflow or lifecycle qualification.
- Windows 11: NOT TESTED.
- DPI 125% / 150%: NOT TESTED.
- Native Windows installer and Authenticode signature: NOT QUALIFIED.
- WinGet / UniGetUI / PyPI: NOT PUBLISHED.
- Real personal-data migration from `%APPDATA%\\PromptForge`: NOT PERFORMED, by design.
- Advisory locking is not a guarantee of full multi-process transactional atomicity.
- Markdown is an interchange format, not a lossless backup; use native JSON for fidelity.

## Privacy
- The public Community edition is code-only and must not contain the user's private prompt library.
- Qualification must use isolated synthetic data directories. Never inspect or modify the user's real `%APPDATA%\\PromptForge` library.
