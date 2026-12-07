> **Rapport historique, non maintenu.** Archivé le 2026-12-07 ; contenu conservé tel quel (état à la date du rapport).

# Pre-launch report — PromptForge Community v0.2.1 candidate

Date: 2026-12-01  
Repository: `nexadiag-creator/PromptForge-Community`  
Branch prepared and pushed: `release/v0.2.1-prelaunch`  
Validated code HEAD: `f08c41d07c43ef0e831beebffadc7e79ccb5f2f8`  
Verdict: **READY WITH EXPLICIT LIMITATIONS**

This report is documentation-only. It does not change the code, packaging or CI
validated at the HEAD above. No release, tag, artifact publication, merge,
visibility change or new public submission was performed.

---

## 1. Executive summary

The public Community repository was audited read-only first, then a single
preparation commit was created on a dedicated branch. Version `0.2.1` is now
consistent in package metadata, runtime version and user-facing documentation.
The distribution is code-only: no prompt library is bundled, no provider is
called, and user data stays outside the installed package.

Local checks, CI on the pushed branch, artifact inspection, clean-venv
installation and Windows smoke checks are green. The verdict is
**READY WITH EXPLICIT LIMITATIONS** because platform support is deliberately
narrowed, LLM names are labels and not integrations, macOS is not qualified,
and the historical private qualification outcomes are neither republished nor
overridden.

## 2. Initial state and preservation

The full audit was completed before any file was modified. Initial state:

- Active qualification branch: `fix/functionalization-v1-2026-11-30`
- Starting HEAD: `9d6f4d73711f13042b30d2bcfb2452011742b89a`
- `origin/main`: `53c9809e0bad0d719458276dc3a69a63d315c32a`
- Historical tag `v0.2.0`: `340351793ff749e910fcd5790681b5d1ac685954`
- Pull request #1: open draft, head `959c43e0629475e20a312826090270e542603843`
- Working tree before editing: clean
- Three independent read-only reviews covered documentation/commands,
  packaging/CI/version and PR/captures/confidentiality.

No reset, clean, destructive rebase, force-push or overwrite of local work was
used. The private repository was not modified and no private snapshot was
transferred.

## 3. Exact change set

One code/documentation commit was created:

- Commit: `f08c41d07c43ef0e831beebffadc7e79ccb5f2f8`
- Subject: `Prepare v0.2.1 prelaunch documentation, metadata and CI`
- Diff from starting HEAD: **23 files changed, 243 insertions, 78 deletions**

Changed files by area:

- Root: `README.md`, `IDEA.md`, `CONTRIBUTING.md`, `SECURITY.md`,
  `.github/workflows/ci.yml`
- Added: `LICENSE`, `CHANGELOG.md`
- Package metadata and source: `V0.02.00/pyproject.toml`,
  `V0.02.00/src/promptforge/{__init__,cli,generator,gui}.py`
- Documentation: `V0.02.00/README.md`, `THIRD_PARTY_NOTICES.md`, `MANIFEST.in`
  and `V0.02.00/docs/{index,guide,tutorial,generator,development}.md`
- Tests: `test_functional_matrix.py`, `test_layered_library.py`, added
  `test_release_metadata.py`

The directory name `V0.02.00/` was intentionally kept: changing it would break
existing documented paths and CI paths without any functional benefit.

## 4. Documentation and command corrections

- One consistent product description: free, local-first, code-only prompt
  engineering toolkit.
- Generated text is provider-neutral; no API key, network service, telemetry or
  outbound LLM call is involved.
- LLM names are now described as built-in labels used for variants and filters,
  not as provider integrations, compatibility claims or qualifications.
- CLI examples no longer use shell angle brackets: replaced by explicit
  `ID`, `DOSSIER` and `FICHIER` placeholders with an explanatory note.
- Import format corrected: a `## Prompt` section holds the body and
  `## Expected Result` is optional.
- Export note added: the CLI writes one file per LLM variant.
- GUI notes corrected: editing is via `Ctrl+E`; `Auto-Suggest` on an empty
  library reports a suggestion in the status bar and does not populate list
  controls.
- Links and issue reporting were checked; security reports now use the private
  GitHub advisory channel.

## 5. Version, metadata and licence

- Version is `0.2.1` in `pyproject.toml`, `promptforge.__version__`, GUI title,
  README files, changelog and developer documentation.
- `readme = "README.md"` and real project URLs were added to `pyproject.toml`;
  no documentation site was invented.
- Build floor raised to `setuptools>=77.0.3`; this is required for the valid
  `license = "MIT"` / `license-files` metadata. With `setuptools==76.0.0` that
  metadata is rejected.
- A root `LICENSE` was added and is byte-identical to `V0.02.00/LICENSE`.
- `CHANGELOG.md` records the candidate and explicitly states that no release
  was published by this preparation.
- Third-party notices now use tested-version ranges instead of implying a
  single universal dependency version.

## 6. CI changes and CI result

- Replaced Node 20 actions with `actions/checkout@v7` and
  `actions/setup-python@v7` (Node 24).
- Kept Qt system libraries, Qt offscreen testing, Ruff and pytest.
- Kept the clean-copy build, code-only asset check and wheel/sdist build.
- Made the dependency audit explicit: `pip-audit --skip-editable` audits third
  party dependencies only; the local package is not on PyPI.
- Added `pip check`, wheel/sdist integrity checks and a clean-venv wheel smoke
  step.

CI run on the validated HEAD:

- Run: `46619779673`
- URL: <https://github.com/nexadiag-creator/PromptForge-Community/actions/runs/46619779673>
- Status: `completed` / `success`
- Job `test`: all 15 steps completed successfully, including checkout v7,
  setup-python v7, Qt libraries, install, Ruff, pytest offscreen, build,
  asset integrity, dependency audit, install check, artifact integrity and
  clean-venv wheel smoke.
- Completed at: `2026-12-01T09:46:47Z`

The earlier green reference run `46459195724` remains intact and was not
replaced.

## 7. Local static and unit checks

Environment: Python 3.12.10, Ruff 0.17.6, pytest 9.2.0, build 1.6.1,
pip-audit 2.10.1.

- `python -m ruff check .` → `All checks passed!`
- `QT_QPA_PLATFORM=offscreen python -m pytest -q` → `84 passed, 3 skipped`
- `python -m pip check` → exit 0
- `python -m pip_audit --progress-spinner off --skip-editable` →
  `No known vulnerabilities found`; local `promptforge` listed as skipped
  editable distribution.
- `git diff --check` → exit 0. Git emitted only line-ending normalization
  warnings; UTF-8 and the original CRLF/LF layout were preserved.

New tests verify version consistency, an empty user library and GUI startup
with an empty library.

## 8. CLI and functional checks

Real wheel installation smoke checks covered:

- `promptforge --version` → `PromptForge v0.2.1`
- `promptforge --help`
- `promptforge list` on an empty library
- `promptforge list --category dev --function general`
- `promptforge stats` on an empty library
- `promptforge generate "Audit a REST API" --level staff --category dev --function audit --llm claude --save`
- `promptforge show <id>`
- `promptforge export <directory> --format md`
- `promptforge import <file> --category dev`
- `promptforge stats` after import

All commands exited 0. The functional matrix uses deterministic synthetic data
created in temporary directories; no private corpus or private count remains in
the public tests.

## 9. GUI and empty-library checks

- Qt offscreen pytest: green locally and in CI.
- New release metadata test instantiates the GUI with an isolated empty user
  directory: zero prompts, zero rows, title contains `v0.2.1`.
- Real Windows `promptforge-gui.exe` was launched with an isolated empty data
  directory and remained running for the smoke window; it was then stopped.
- The screenshots in `docs/screenshots/` are unchanged and are documented as
  illustrative user-created demo data. None is bundled with the package.

## 10. Packaging and artifact integrity

Artifacts were built from a clean `git archive` of `f08c41d`:

| Artifact | Size | SHA-256 |
|---|---:|---|
| `promptforge-0.2.1-py3-none-any.whl` | 39,062 bytes | `710f8716baf5fa126622e6addc885255edaeef3e1c51ff85cc828bd134a5174f` |
| `promptforge-0.2.1.tar.gz` | 50,452 bytes | `da3b4c28b21e140861033097d5b9de7f9601a37efb626ed2c4f537778d525b4d` |

- Wheel: 20 entries; sdist: 43 entries.
- Metadata version: `0.2.1`; license expression: `MIT`.
- Project URLs present in metadata: Homepage, Source, Issues and Documentation.
- Zero `assets/library/prompts/*.json` entries in either archive.
- The library directory contains only `.gitkeep`; no categories, geometry,
  favorites or user data files are packaged.
- No `site-packages` path is present in archive entry names.
- These artifacts are local validation outputs only and were not published.

## 11. Clean installation and Windows smoke

A fresh virtual environment installed the wheel and all dependencies:

- `pip check` green after installation.
- Installed distribution version: `0.2.1`.
- CLI version, help, list, filtered list, stats, generate, show, export and
  import all succeeded.
- Export produced one Markdown file per variant with prompt body and expected
  result sections.
- Real GUI executable smoke succeeded on Windows with Qt offscreen.
- User data was written to the configured data directory, not to package root
  or `site-packages`; package scan returned zero JSON files.
- After uninstalling and reinstalling the same wheel, the previously created
  prompts and statistics were still listed.
- `pip check` remained green after reinstallation.

## 12. Privacy and confidentiality review

- No private prompt corpus, private report, user library, secret, API key,
  personal path, e-mail address in screenshot metadata or user data was found
  in tracked files or built artifacts.
- Screenshots were previously hashed and inspected: no EXIF/tEXt metadata,
  taskbar, local path, user identity or e-mail address.
- Content scans of wheel and sdist returned no private data strings. Three
  matches in the sdist were legacy generic exclusion/detection markers in
  `MANIFEST.in` and `test_packaging_leak.py`; no file with those names exists in
  the repository, and no corresponding content was packaged.
- Historical private qualification outcomes are not republished in this report
  and are not changed by it.
- The Community library starts empty; all library content is user-created.

## 13. Explicit limitations and non-claims

- No LLM provider is called. The nine LLM names are labels only; no integration,
  API compatibility, model qualification or benchmark result is claimed.
- Windows: wheel installation, CLI and offscreen GUI smoke verified. A full Qt
  desktop run without the offscreen plugin can fail on this host with a QtCore
  DLL load error; the offscreen GUI and packaged executable smoke are the
  validated paths.
- Linux: CI and Qt offscreen tests verified.
- macOS: not qualified.
- Python 3.11 is declared; Python 3.12 is validated by CI. Other versions are
  not validated.
- No prompt library is supplied; first-run usefulness depends on the user
  adding their own prompts.
- pip-audit covers third-party dependencies only. The local package is not
  published on PyPI and is therefore not audited by that tool.
- This candidate does not demonstrate any commercial offering or paid demand.

## 14. Release-state preservation

- `origin/main` remains `53c9809e0bad0d719458276dc3a69a63d315c32a`.
- The qualification branch remains `9d6f4d73711f13042b30d2bcfb2452011742b89a`.
- Tag `v0.2.0` remains `340351793ff749e910fcd5790681b5d1ac685954`.
- The public `v0.2.0` release assets are unchanged; their published digests are
  still `5b0a870522a5a04ec6b24891195d58183e8c7666cd2126dffb722d8d7c6203bd`
  (wheel) and
  `59870096347a8594de7ce6c14d4bf0603af9d51ef590fce26d28468ed1b32e68`
  (sdist).
- Pull request #1 remains open, draft and untouched. Its head is still
  `959c43e0629475e20a312826090270e542603843`; it is fully contained in the
  starting HEAD and is superseded by later work.
- Only `release/v0.2.1-prelaunch` was pushed. No merge, tag, release, asset
  upload, visibility change or new publication was performed.

## 15. Final decision

All required checks are green and the repository is coherent, documented and
presentable for a community release review. The remaining points are declared
limitations rather than defects: narrowed platform qualification, label-only LLM
naming, empty first-run library and the audited-dependency scope.

**Verdict: READY WITH EXPLICIT LIMITATIONS.**

The next action belongs to the repository owner: review the pushed branch, then
decide whether to merge, tag or publish. No such action was taken by this
preparation.
