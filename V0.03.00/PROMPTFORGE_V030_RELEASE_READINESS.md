# PromptForge v0.3.0-dev — Release Readiness

> **Note de traçabilité (2026-12-05)** : les compteurs ci-dessous (209) reflètent un état **antérieur** et sont **conservés tels quels** (non réécrits). État final consolidé : **230 tests / 72,84 %** — voir `PROMPTFORGE_V030_CONSOLIDATION_REPORT.md`.

Date: 2026-12-04

## Verdict

**PRE-RELEASE PUBLISHED (v0.3.0) — NOT A STABLE RELEASE. Remaining qualification gaps apply.**

> Status update (2026-12-07): v0.3.0 published as GitHub pre-release (tag `8b11b19`, unsigned Windows installer, SHA-256 `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`). Local `winget install --manifest` OK (hash verified, ARP matched ProductCode). WinGet PR microsoft/winget-pkgs #499099 open/in validation (not indexed). Not tested: SmartScreen browser download, Windows Sandbox, full admin qualification. CLI not added to PATH by installer. No PyPI.

The data-integrity work for v0.3.0 is implemented and automatically tested.
Release gates that require a physical Windows environment, lifecycle testing
and explicit human authorization remain open.

## Gate table

> Note (2026-12-07): rows below are historical working notes; where they conflict with the status banner above, the banner + real release/CI/winget evidence wins. Kept for traceability.

| Gate | Status | Notes |
|---|---|---|
| Core data-loss protections (create/edit/rename/import/delete/export/migrate) | ✅ PASS | Automated tests, core + CLI |
| Explicit load errors for corrupt hand-edited JSON | ✅ PASS | `title:123`, uppercase variant key, duplicate id |
| Windows reserved identifiers | ✅ PASS (validation) | End-to-end device-name write not exercised |
| Atomic writes / no temp residue | ✅ PASS | Advisory lock, unique temp, recheck |
| Backup / restore / SHA manifest | ✅ PASS (automated) | Restore refuses existing target; manifest + favorites hash tampering detected |
| CLI `backup`/`restore`/`validate` | ✅ PASS (automated) | Round-trip and corrupt-file exit code tested |
| Export no-silent-overwrite (CLI + GUI) | ✅ PASS (automated) | Markdown/JSON/bulk prevalidated; `--overwrite` explicit |
| GUI rename/duplicate protections | ✅ PASS (automated, offscreen) | Rename onto existing id blocked before write; `_copyN` |
| Native JSON export/import + bundle | ✅ PASS (automated) | Schema v1, favorites preserved |
| Favorites export/import/backup | ✅ PASS (automated) | Merged on import; backed up with SHA256 |
| Test isolation from real library | ✅ PASS | Forced disposable env roots in `conftest` |
| Save/load prompt size limit parity (2 MiB) | ✅ PASS | Save refuses oversized before write; load refuses oversized |
| Markdown export→import field preservation | ✅ PASS | Structured export layout + import parsing |
| Accent folding / French handling | ✅ PASS (automated) | Generated ids/categories ASCII-folded; accent-insensitive search; language directive |
| Full suite on PySide6 6.12.1 | ✅ PASS | 209 passed, 4 skipped (offscreen) |
| Full suite on PySide6 6.6.0 (min) | ✅ PASS | 209 passed, 4 skipped (offscreen) |
| Typing (mypy, configured) | ✅ PASS | `check_untyped_defs = true`, 18 files, 0 error |
| Typing (`mypy --strict`) | ✅ PASS | 0 errors (was 102; all modules annotated) |
| GUI layout (offscreen) | ✅ PASS | 1280×780, 0 clipped, 0 overlap (FR & EN) |
| i18n FR/EN | ✅ PASS (offscreen) | GUI labels + CLI `lang` command; catalog expanded |
| `twine check` | ✅ PASS | wheel + sdist PASSED (twine 7.0.0) |
| First run (no bundled library) | ✅ PASS | silent (debug); no false warning |
| Local install/uninstall + persistence | ✅ PASS (local) | silent, temp data preserved, `%APPDATA%` untouched |
| Coverage gate (≥70%) | ✅ PASS | 72.4% |
| Packaging build + `twine check` | ✅ PASS | Artifacts built outside repo |
| Clean-venv wheel smoke | ✅ PASS | CLI + import |
| `pip-audit` (runtime deps) | ✅ PASS | Clean after upgrading throwaway venv pip |
| Physical Windows 10 GUI | ❌ NON VÉRIFIÉ | Not executed |
| Physical Windows 11 GUI | ❌ NON VÉRIFIÉ | Not executed |
| Reboot / lifecycle / install-update-uninstall | ❌ NON VÉRIFIÉ | Not executed |
| Installer (if desired) | ❌ NON VÉRIFIÉ | Not built, not published |
| Full inter-process concurrency | ⚠️ RÉSERVE | Best-effort advisory lock only |
| Lossless Markdown round-trip | ⚠️ RÉSERVE | Not claimed; native JSON is the fidelity path |
| GUI import (Markdown + native JSON) | ✅ PASS (offscreen) | Implemented (`_import_gui`) and tested; physical GUI not qualified |
| Version bump to `0.3.0` | ⏸️ BLOQUÉ BY POLICY | Only after qualification |

## Release blockers

> **Historical (2026-12-04) + status update (2026-12-07).** Items below marked RESOLVED/CHANGED reflect later evidence; remaining gaps are still open.

1. Physical Windows 10/11 GUI and data-loss scenarios (import same name, rename onto existing id, `con` id) not exercised end-to-end. — **Still open (not fully qualified).**
2. Reboot / full lifecycle / install-update-uninstall — **Partially evidenced** (local silent install/uninstall + data preserved in temp tests; not full physical qualification). **Still open.**
3. Installer: v0.3.0 Windows installer **built and published** as GitHub pre-release asset (`PromptForge-Setup-0.3.0.exe`, unsigned, SHA-256 `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`). Local manifest install verified (hash/ARP). **Not code-signed; not fully admin/Sandbox/SmartScreen-download qualified.**
4. Human authorization for push/merge/tag/release/publication — **Granted for documented pre-release actions only** (see git/GitHub history). Stable release / PyPI / WinGet indexing still require explicit decisions.

## Distribution channel status (2026-12-07 update)

- v0.3.0 GitHub **pre-release** published (wheel + sdist + Windows installer + SHA256SUMS). Not marked latest/stable.
- WinGet: manifest PR **microsoft/winget-pkgs #499099 open / in validation** (not indexed/available). Local `winget install --manifest` PASS.
- PyPI: **not published**.
- v0.2.1 remains the previous published Python wheel/sdist release line.

## Actions explicitly NOT performed (historical, 2026-12-04 snapshot)

- No `git` history rewrite, reset, clean, force-push, branch deletion.
- No push to `main`, no PR merge, no tag, no GitHub release.
- No PyPI / WinGet / installer publication.
- No version metadata bump.
- `V0.02.00/` and released `v0.2.1` left unchanged.

## Status update (2026-12-07, supersedes items above where noted)

- Pre-release actions performed with explicit authorization: PRs merged to `main`, tag `v0.3.0` created, GitHub **pre-release** published (not latest/stable), WinGet manifest PR microsoft/winget-pkgs #499099 opened (in validation, not indexed). No PyPI publication. No force-push/history rewrite.
- `V0.02.00/` and released `v0.2.1` remain unchanged.

## Recommended next step

1. Complete remaining physical qualification (Windows 11, SmartScreen browser download, Windows Sandbox, full admin/lifecycle) with evidence.
2. Resolve WinGet PR #499099 validation/indexing outcome (no claim of availability before merge).
3. Decide stable release / signing / PyPI only with explicit authorization and fresh evidence.
