# PromptForge v0.3.0-dev — Qualification Report

> **Note de traçabilité (2026-12-05)** : les compteurs ci-dessous (209 tests ; targeted 54) reflètent un état **antérieur** et sont **conservés tels quels** (non réécrits). État final consolidé : **230 tests / 72,84 %** — voir `PROMPTFORGE_V030_CONSOLIDATION_REPORT.md`.

Date: 2026-12-04
Scope: `V0.03.00/` only. `v0.2.1`, `V0.02.00/`, `main`, PR #6 untouched.
Package version: `0.2.1` (intentional; **not** bumped).

## Status legend

- **CONFIRMÉ** — reproduced and verified in this environment.
- **NON VÉRIFIÉ** — not executed here; must not be presented as passing.
- **ÉCHEC** — executed and failed.
- **RÉSERVE** — known limitation or incomplete guarantee.
- **BLOQUÉ** — cannot be concluded in this environment.

## Environment actually used

| Item | Value |
|---|---|
| OS | Windows (`win32`) — **not** a clean physical Win10/Win11 qualification lab |
| Python | 3.12.10 |
| Qt A | PySide6 6.12.1 (`dev-venv`) |
| Qt B | PySide6 6.6.0 (`pf-qt66-venv`, minimum supported) |
| Display | `QT_QPA_PLATFORM=offscreen` (headless) |

> Qt offscreen is **not** physical GUI qualification.

## Automated results

| Check | Result | Status |
|---|---|---|
| `compileall src tests` | OK | CONFIRMÉ |
| `ruff check src tests` | `All checks passed!` | CONFIRMÉ |
| mypy (configured, `check_untyped_defs = true`) | **0 error, 18 files** | CONFIRMÉ |
| mypy `--strict` | **0 errors** (was 102) | CONFIRMÉ |
| GUI layout (offscreen, FR & EN) | 1280×780, 0 clipped, 0 overlap | CONFIRMÉ (offscreen) |
| i18n FR/EN (GUI labels + CLI `lang`) | offscreen render FR+EN; catalog expanded | CONFIRMÉ (offscreen) |
| First run (bundled library absent) | silent (debug only), no user-facing warning | CONFIRMÉ |
| Local install → first launch → persistence → reinstall → uninstall | silent, data preserved, `%APPDATA%` untouched | CONFIRMÉ (local, temp data) |
| `twine check` (wheel + sdist) | PASSED (twine 7.0.0) | CONFIRMÉ |
| Full pytest, PySide6 6.12.1, offscreen | **209 passed, 4 skipped** | CONFIRMÉ |
| Full pytest, PySide6 6.6.0, offscreen | **209 passed, 4 skipped** | CONFIRMÉ |
| Targeted integrity suite | **54 passed** | CONFIRMÉ |
| Test isolation (real library untouched) | `conftest` forces disposable data/config/cache/backup roots; asserted by test | CONFIRMÉ |
| `pip check` (dev env) | No broken requirements | CONFIRMÉ |
| `python -m build` | wheel + sdist built (metadata `0.2.1`) | CONFIRMÉ |
| `twine check` | wheel PASSED, sdist PASSED | CONFIRMÉ |
| Clean-venv install of wheel | `promptforge --version` → `PromptForge v0.2.1`; import OK | CONFIRMÉ |
| `pip-audit` on clean smoke env | No known vulnerabilities (after upgrading venv pip) | CONFIRMÉ (runtime deps) |
| Packaging leak tests (private prompts) | Included and passing in full suite | CONFIRMÉ |

Artifacts were built to `C:\Users\user\AppData\Local\Temp\opencode\pf-v030-dist`
(outside the repository). No publication, no upload.

## Mandatory data-loss scenarios

| # | Scenario | Automated evidence | Physical GUI | Status |
|---|---|---|---|---|
| 1 | Import a file whose prompt id already exists | `test_import_markdown_collision_preserves_original`, `test_cli_import_markdown_collision_preserves_original` — original unchanged, CLI exit 1; GUI: `test_gui_import_gui_collision_refused` | GUI import offscreen-tested, not physically qualified | **CONFIRMÉ (core/CLI/GUI offscreen)** / physical **NON VÉRIFIÉ** |
| 2 | Rename a prompt onto an existing prompt id | `test_replace_prompt_rename_collision_preserves_both` — both prompts unchanged; editor now blocks pre-save with a clear dialog | Not executed physically | **CONFIRMÉ (core)** / GUI **NON VÉRIFIÉ** |
| 3 | Identifier `con` (and `nul`, `aux`, `com1`, `lpt1`, `prn`) | `test_windows_reserved_names_rejected`, `test_save_prompt_rejects_reserved_id`, `test_generator_avoids_windows_reserved_id` — rejected/avoided before write | Windows device-name write path not exercised end-to-end | **CONFIRMÉ (validation)** / FS **NON VÉRIFIÉ** |

Additional regression scenarios covered: `"title": 123`, variant key `"Claude"`,
invalid UTF-8 import, malformed JSON, unknown fields, cross-category duplicate id,
duplicate id in a bundle, bundle collision with no partial write, export
prevalidation with no partial output, temp/lock residue absence, favorites
round-trip/merge (no existing favorite dropped), corrupt favorites blocking
import, backup including/verifying `favorites.json`, deletion of a user
override revealing a bundled prompt without false failure, backup manifest and
favorites-hash tampering detection, restore refusing an existing target, CLI
`backup`/`restore`/`validate`, advisory write-lock contention, CLI Markdown and
JSON export refusing overwrite until `--overwrite`, GUI export/bulk-export
collision refusal with no partial output, GUI editor rename collision blocked
before write, GUI duplicate `_copyN`, GUI favorites/geometry isolation via
`PROMPTFORGE_DATA_DIR`, and corrupted GUI favorites never silently rewritten,
save-side oversized prompt refusal, Markdown export→import field preservation,
accent-folding for French ids/categories, accent-insensitive search and
generator matching, French stop-word title trimming and language directive in
generated prompts, plus a French-user end-to-end scenario (generate → save →
reload → accent-insensitive search → native export/import).

## What remains NON VÉRIFIÉ / BLOQUÉ

- Physical Windows 10 and Windows 11 GUI runs, with real file dialogs.

### Physical Windows campaign — checklist prepared, **not executed**

To be run on disposable physical Win10 and Win11 machines (no personal data):

1. **Data-loss scenarios (mandatory)**:
   - Import d’un fichier Markdown dont l’id existe déjà → refus, original intact, exit ≠ 0.
   - Renommage vers un id existant → bloqué par l’éditeur, les deux prompts intacts.
   - Identifiant réservé (`con`, `nul`, `aux`, `com1`, `lpt1`, `prn`) → refus.
2. **French-user scenario** (automated core already green):
   - Prompt FR avec accents → génération → sauvegarde → rechargement → recherche accent-insensible → export/import natif.
3. **Prompt oversized** (2 MiB) → sauvegarde refusée proprement.
4. **Reboot / persistance** : fermeture GUI → reboot → rouverture → favoris/géométrie/prompts intacts.
5. **Lifecycle** : install → update → uninstall (ou venv/pip si installer natif décidé).
6. **GUI physique** : Win10 + Win11 réelles, PySide6 >= 6.6 (minimum), file dialogs réels.
- Reboot / restart behavior and session persistence.
- Exhaustive physical GUI lifecycle (install → update → uninstall).
- Native installer (if one is wanted); no installer was built or published.
- macOS / Linux physical qualification.
- Full inter-process concurrency proof (only advisory lock + recheck tested).
- Lossless Markdown round-trip (explicitly **not** claimed; native JSON only).
- Physical GUI import of Markdown/JSON (implemented and offscreen-tested; not physically qualified).

## Honest verdict

**QUALIFICATION PARTIELLE — RÉSERVES.**

The automated core/CLI guarantees and packaging checks are solid in this
environment. v0.3.0 is **not** qualified for release because the physical GUI,
Windows lifecycle and minimum-configuration end-to-end checks above remain
open.
