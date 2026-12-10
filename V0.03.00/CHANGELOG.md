# Changelog

## [0.3.2] - Unreleased (not published)

### Data format (variant name, optional)
- Optional `name` field for LLM variants (UI label/rename support). Default is empty.
- Backward compatibility: libraries/prompts saved by 0.3.1 (without `name`) load and save normally in 0.3.2; missing `name` is treated as empty.
- Forward compatibility (IMPORTANT): a prompt/native JSON **containing a non-empty `name`** is **NOT readable by v0.3.1**. v0.3.1 rejects unknown variant fields (exact load error observed: `unknown variant fields in 'claude': ['name']`; native import: `PromptValidationError: unknown variant fields: ['name']`). To preserve 0.3.1 readability, 0.3.2 writes `name` only when it is non-empty.
- Backups (schema v1): backups copy prompt JSON as-is. A backup containing named variants includes `name` and is therefore not readable by 0.3.1; backups with no names remain 0.3.1-readable.
- UI: editor warns before saving a prompt that contains non-empty variant names (0.3.1 compatibility notice).

## [0.3.1] - 2026-12-08 (GitHub pre-release, not latest)
- Status: Published as GitHub pre-release (tag `v0.3.1` on `ff39d04`), not marked latest/stable. No PyPI. No WinGet PR opened/updated.
- Hardening fixes (from merged PR #14):
  - GUI editor: show category input on empty library; start new prompts with one variant; avoid headless discard-confirm hang and keep a single discard-confirmation path.
  - CLI: escape user-controlled fields in Rich output (`show`, `list`, `search`, interactive/import messages); configure UTF-8 stdio on Windows; add Markdown export non-reversible note.
  - Core/library: no `Path.cwd()` fallback for bundled library discovery; missing bundled library logged at debug (not error).
  - Search: Unicode-safe case folding (preserves non-Latin scripts; avoids Arabic empty-query normalization).
  - GUI: clearer PySide6 install hint for wheel/installer users.
  - Build: CLI PyInstaller bundle excludes PySide6/shiboken6/PIL (packaging size reduction; functional qualification required).
  - CI: Python 3.11/3.12 matrix on Linux/Windows, job timeouts, setuptools upgrade before pip-audit.
- Validation (verified): local full suite `271 passed, 4 skipped, 76.78%` (Python 3.12.10, Windows, QT offscreen, isolated temp dirs); ruff/mypy/compileall PASS; PR #14 CI green (8/8 jobs, 2 runs) before squash merge.
- Limits (not claimed): installer not signed; SmartScreen warning observed once at launch by external tester (Chrome/Windows 11, single observation; no full matrix); Windows 10/11 external QA reported for v0.3.0 issues but v0.3.1 installer real-machine qualification not completed in this PR; no WinGet publication/indexing; no PyPI.


## [0.3.0] - 2026-12-07 (GitHub pre-release, not latest/stable)
- Published as GitHub pre-release (tag `v0.3.0` on `8b11b19`), not marked latest/stable.
- Assets: `promptforge-0.3.0-py3-none-any.whl`, `promptforge-0.3.0.tar.gz`, `PromptForge-Setup-0.3.0.exe` (Windows, unsigned, per-user), `SHA256SUMS.txt`.
- Installer SHA-256: `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`.
- Local validation reported: `winget validate` + `winget install --manifest` OK (hash verified, ARP matched ProductCode); Defender local scan no detection.
- WinGet manifest submission: PR microsoft/winget-pkgs #499099 **open/in validation** (not indexed/available).
- Not tested: Windows Sandbox, full admin qualification. CLI not added to PATH by installer (known limitation).
- No PyPI publication. v0.2.1 remains the previous Python wheel/sdist release line.

## [0.3.0rc1] - 2026-12-07 (GitHub pre-release, published)
> `v0.3.0rc1` was published as a GitHub pre-release (earlier RC). Not stable/latest. v0.2.1 remains the previous Python wheel/sdist release line.

### Hardening pass (this session)
- Compatibility (read-tolerant, safe): legacy variant keys/LLM fields with uppercase letters (e.g. `"Claude"`) are normalized to lowercase on load with a warning log; the source file is never modified on load. Ambiguous collisions after normalization are rejected explicitly. Added compatibility/non-regression tests.
- Fixed a real defect: `_gui_app.py` was double-encoded (mojibake) — all French
  GUI strings and box-drawing rendered as `Ã©`/`â€`. Re-saved as clean UTF-8 and
  added `tests/test_source_encoding.py` to fail on any future mojibake.
- i18n: routed 100% of GUI/editor user-facing strings through the FR/EN catalog
  (dialogs, context menu, editor, onboarding, status) — no hardcoded French left;
  onboarding is now language-aware.
- Markdown import capped at 2 MiB (parity with JSON) and read once; invalid UTF-8
  and oversize raise explicit `PromptValidationError`.
- Design system: removed the duplicated per-window `STYLE`; `design.base_stylesheet`
  is now the single source of truth; theme selectable via `PROMPTFORGE_THEME`
  (dark default, light wired) and applied to both stylesheet and QPalette.
- CI: added a `windows-latest` job (ruff, mypy, offscreen pytest, encoding guard).

### Finalization pass (this session)
- Typing: all modules annotated; `mypy --strict` errors reduced 159 → 102 → **0**. Configured `mypy` (`check_untyped_defs = true`) stays at 0 error over 18 files.
- i18n: expanded FR/EN catalog and wired the main GUI labels (header, menu, filters, buttons, tabs, status) to it; new CLI `promptforge lang [fr|en]` to show/set the language.
- GUI: fixed a real layout defect — the generator combos forced a ~2300px minimum window and the left panel collapsed to 84px (clipped labels). Now 1280×780, 0 clipped, 0 overlap in FR and EN (offscreen, programmatic inspection + PNG). `_backup_gui` restores `PROMPTFORGE_BACKUP_DIR` (no global leak).
- Docs: realigned GUI-import statements, test counts (207), typing scope and packaging notes.
- Packaging: wheel + sdist rebuilt outside the repo (version 0.2.1, no private prompts, no caches); `twine check` **PASSED** (twine 7.0.0); clean-venv wheel smoke OK.
- Reliability: the optional bundled library is absent by design in the local-first distribution; `_find_library_dir` now logs at **debug** (was a misleading `warning` on every first run). Added `tests/test_first_run.py`.
- Local qualification (automated, temp data, `%APPDATA%` untouched): silent install → first launch → cross-process persistence → same-version reinstall → silent uninstall, all PASS. True v1→v2 upgrade remains NOT TESTED (version bump not authorized).

### Data integrity
- No silent creation/overwrite; `save_prompt`, `save_prompt_json`, `create_prompt`, `create_new_prompt`.
- PR6/M4 `M3B-COLLISION-IMPORT-MARKDOWN-001` reproduced/remediated in v0.3.0 base: `import_markdown` anti-collision + invalid UTF-8 explicit.
- Safe `replace_prompt`, rename collision, backup, `update_prompt`.
- Safer `delete_prompt`, ambiguous duplicate, backup, verify, no bundled deletion.
- Windows reserved names; strict `_load_prompt_json`; corrupted `_load_errors`; `get_load_errors`.
- Safe `migrate_markdown` `prompts_dir`, no silent overwrite, no partial.
- `save_to_library` no silent replacement + `_counter`.
- `_badge` HTML escaped.
### Integrity / formats
- `integrity.py` atomic write + backup + SHA256; no `.tmp`; recheck; no full concurrency claim.
- Native versioned JSON `native_json.py`, `schema_version=1`, `promptforge-native-json`, strict, `favorites`, `export_native_json`, `import_native_json`.
- `import_markdown_many` prevalidate + rollback created; no silent partial; not full inter-process.
- `export_prompts` no silent overwrite; atomic; `overwrite`; Markdown not full fidelity.
- `backup_library`, `restore_library`, SHA manifest.
### CLI/GUI
- CLI `json-export`, `json-import`, `import-markdown`, `import-markdown-many`, `backup`, `restore`, `validate`, `--overwrite`.
- `favorites.json` safe atomic + corrupt no silent rewrite; native JSON export includes favorites and import **merges** them; backup includes `favorites.json` + SHA.
- Editor rename onto another prompt's id blocked with explicit dialog; reserved id/category validated before save.
- `_migrate_legacy_user_files`; `_export_prompt` no silent overwrite; `_duplicate_prompt`; `_save`.
- Tests are isolated: `conftest` forces data/config/cache/backup env to a disposable session dir (never the real library).
### Not done / reserves
- no version bump; no publication; no Windows 11/min PySide6/macOS/lifecycle; no full GUI physical v0.3.0; no full concurrency; no full Markdown fidelity.

### French / quality-of-use hardening (this session)
- Save-side prompt size guard (`MAX_PROMPT_JSON_BYTES = 2 MiB`) now matches the
  load-side ceiling: oversized prompts are refused before writing with an
  explicit error instead of being silently dropped on reload.
- Markdown export now emits a structured round-trippable layout (title,
  blockquote description, `## Prompt`, `**System Prompt:**`, `**Notes:**`,
  `## Expected Result`) and import parses it back; export→import keeps
  title/description/prompt/notes/system/expected in their own fields.
- Accent-folding helpers (`_strip_accents`, `_fold_search`, `_slugify`):
  generated ids and categories are ASCII-folded (`Réviser le code déployé` →
  `reviser_le_code_deploye`), accented category folders (`Développement`) are
  accepted on import, and search/generator matching is accent- and
  case-insensitive.
- Generated prompts now include a language directive: the LLM is told to
  respond in the same language as the task description.
- Generated titles trim stop words; generated ids are deterministic ASCII
  slugs; generated categories/functions are accent-insensitive.
- New regression tests: oversized save, Markdown export→import fidelity,
  accent folding, French stop-word title trim, generator id/function accents,
  French-user end-to-end scenario (generate → save → reload → accent search →
  native export/import).
