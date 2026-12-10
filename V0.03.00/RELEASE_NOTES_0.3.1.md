# PromptForge v0.3.1 — Release Notes (GitHub pre-release)

> **Status:** Published as a GitHub **pre-release** (not latest/stable). Tag `v0.3.1` on `ff39d04`. No PyPI. No WinGet PR opened/updated.

## What this release is for
v0.3.1 is a hardening/QA-fix release for issues reported after v0.3.0.

## Verified fixes (code + tests/CI)
- **GUI (empty library):** category input is shown when library has no categories; new prompt starts with one editable variant; discard confirmation path is single (and guarded for headless/offscreen contexts).
- **CLI Rich markup:** user-controlled prompt fields are escaped in Rich table/panel output (`list`, `search`, `show`, interactive/import paths), preventing MarkupError on tokens like `[/]`.
- **Windows CLI stdio encoding:** UTF-8 stdio configuration/fallback added for Windows redirected output (reduces UnicodeEncodeError risk).
- **Search:** Unicode-safe case folding preserves non-Latin scripts and avoids Arabic empty-query normalization returning all prompts.
- **Bundled library lookup:** no `Path.cwd()` fallback; missing bundled library logged at DEBUG.
- **GUI install hint:** clearer PySide6 missing-message for wheel/installer users.
- **CLI packaging:** PyInstaller CLI excludes PySide6/shiboken6/PIL (size reduction; requires functional smoke test).

## Validation (verified)
- Local (Windows, Python 3.12.10, QT_QPA_PLATFORM=offscreen, isolated PROMPTFORGE_* temp dirs): `ruff` PASS, `mypy` PASS, `compileall` PASS, `pytest` PASS (`271 passed, 4 skipped, 76.78%`, coverage >= 70%).
- PR #14 CI before merge: 8/8 jobs green (Linux/Windows, Python 3.11/3.12, 2 runs).

## Limits / not claimed
- SmartScreen: the installer is unsigned. One external tester on Windows 11 (Chrome download) reported no warning at download and a Microsoft Defender SmartScreen warning at launch, with the publisher shown as unknown and a "Run anyway" option. Single observation, not a full matrix. Verify the SHA-256 before running.
- **Windows 10 and 11:** external QA reported v0.3.0 issues on Windows 11; v0.3.1 real-machine install/first-run/functional qualification is **not completed** by this prep PR.
- No WinGet publication/indexing (manifest winget PR remains separate and blocked until real installer is published with matching SHA256).
- No PyPI publication.

## Winget manifest note
`V0.03.00/winget/*` is bumped to `0.3.1` with placeholder `InstallerSha256` (zeros) intentionally because the real v0.3.1 installer is not published yet. The real hash must be set only after the real v0.3.1 installer asset is published. Publication guard remains `check_winget_manifest.py` (and WinGet PR only after published asset + matching hash).

## Release checklist (after merge, before any publish)
- Rebuild v0.3.1 installer once from merged main commit (outside repo).
- Record installer name/size/SHA256.
- Qualify: install, first launch, create first prompt on empty library, variants, JSON import/export, uninstall, user data preserved.
- Then update manifest SHA256/URLs to real published asset, create tag/release only with explicit authorization.
