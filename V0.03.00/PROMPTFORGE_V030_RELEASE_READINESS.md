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

1. Physical Windows 10/11 GUI and data-loss scenarios (import same name,
   rename onto existing id, `con` id) not exercised end-to-end.
2. Reboot, session persistence and install/update/uninstall lifecycle not run.
3. **Installer decision/validation.** Lot-2 native installer **built + requalified in isolation** (`installer/PROMPTFORGE_V030_POSTFIX_INSTALLER_QUALIFICATION.md`, `PromptForge-Setup-0.2.1-postfix.exe` SHA `4397…1E4F0`, not signed, **not published**); **not** physically qualified (Lot 1).
4. Human authorization for any push, merge, tag, release or publication.

> Working plan (validated): Lots 2–3
> (installer / WinGet / UniGetUI) remain conditional on a real, verifiable
> distribution artifact; Lot 4 (bump + release) remains under explicit
> authorization.

## Distribution channel status (WinGet / UniGetUI / PyPI / download)

- Artifacts (wheel + sdist) built locally and validated (`twine check`, clean-venv
  smoke, `pip-audit`): **PASS** — but **not yet hosted/downloadable** for end users.
- WinGet / UniGetUI integration: **BLOCKED** — no published native installer, no manifest
  created/validated/submitted. Native installer **built + isolated-qualified** locally;
  not part of release readiness gates until physical qualification + release decision.

## Actions explicitly NOT performed

- No `git` history rewrite, reset, clean, force-push, branch deletion.
- No push to `main`, no PR merge, no tag, no GitHub release.
- No PyPI / WinGet / installer publication.
- No version metadata bump.
- `V0.02.00/` and released `v0.2.1` left unchanged.

## Recommended next step

Run the physical Windows qualification checklist in
`PROMPTFORGE_V030_QUALIFICATION_REPORT.md` on a disposable Win10 and Win11
machine, including the three mandatory data-loss scenarios. Only after those
pass — and with explicit authorization — consider the `0.3.0` bump and release
steps.

