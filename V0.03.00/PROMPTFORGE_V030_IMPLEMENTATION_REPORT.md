# PromptForge v0.3.0-dev — Implementation Report

> **Note de traçabilité (2026-12-05)** : les compteurs ci-dessous (209 tests) reflètent un état **antérieur** et sont **conservés tels quels** (non réécrits). État final consolidé : **230 tests / 72,84 %** — voir `PROMPTFORGE_V030_CONSOLIDATION_REPORT.md`.

Date: 2026-12-04
Base: v0.2.1 (`main` unchanged). Work lives only in `V0.03.00/`.
Version metadata: intentionally still `0.2.1` (no bump before qualification).

## 1. Core integrity policy

`src/promptforge/core/integrity.py` (new)

- `write_lock(path)`: best-effort advisory lock (`.name.lock`, stale reclaim).
  Explicitly **not** a distributed transaction or full inter-process guarantee.
- `atomic_write_bytes/text/json`: unique sibling temp (`uuid`), `fsync`,
  `os.replace`, existence re-check under lock, no `.tmp`/`.lock` residue.
- `backup_file`: unique backup name, never overwrites a previous backup.
- `sha256_file`, `WriteResult`, `is_windows_reserved_name`.

`src/promptforge/core/library.py`

- `_validate_slug`: safe slug + Windows reserved names (case/extension variants).
- `_parse_markdown_prompt`: shared Markdown parser; ids normalized to safe slugs,
  categories validated, reserved/invalid ids raise instead of being accepted.
- `_load_prompt_json`: strict typed loading (`_expect_str`, `_expect_str_list`),
  non-empty variants, no unknown fields/variant fields, size limit, corrupt file
  recorded in `_load_errors` (never silent).
- `_load_prompt_md`: records explicit load errors (no silent `None`).
- `_load_prompts_dir`: duplicate ids in one layer reported, not silently resolved.
- `save_prompt_json`: atomic, `overwrite=False` default, no predictable temp.
- `save_prompt`: refuses existing id/file; refuses cross-category duplicate even
  with `overwrite=True`; backup on explicit overwrite; stays fail-closed.
- `replace_prompt`: rename/move collision refused; backup old file; write new
  first, delete old only after success; explicit move across categories.
- `delete_prompt`: ambiguous duplicate handling; backup; per-category reload
  verification (no false "still present" after deleting one of two copies).
- `export_prompts` / `export_native_json`: prevalidate all targets and detect
  in-batch collisions before writing; refuse existing files unless `overwrite`.
- `import_markdown`: invalid UTF-8 → `PromptValidationError`; collision check
  before write; existing prompt never overwritten.
- `import_markdown_many`: prevalidate all, collision/duplicate check, write new
  only, rollback created files on failure, reload.
- `import_native_json_bundle`: schema validation, duplicate-id and live-library
  collision checks before any write.
- `migrate_markdown`: actually uses `prompts_dir`, validates slugs, refuses
  existing targets, rolls back created files on error.
- `backup_library` / `restore_library`: SHA256 manifest + favorites hash,
  restore into separate target, never overwrite live library, never delete
  live data; backups default next to the library (`<data>/backups`).
- `load_favorites` / `save_favorites` / `add_favorites`: validate list[str],
  atomic write + backup, merge on native import (never drop existing).
- `get_load_errors`: explicit surface for corrupt/ambiguous files.
- `delete_prompt`: deleting a user override may reveal a bundled prompt; this
  now returns success instead of a false "still resolves" error.

`src/promptforge/core/native_json.py`

- Versioned native schema (`schema_version=1`, `kind`), strict validation,
  `prompt_to_native` / `native_to_prompt`, bundle conversion preserving
  favorites, no invented fields.

## 2. CLI

`src/promptforge/cli.py`

- `json-import` detects `kind=promptforge-native-json-bundle` and imports the
  bundle; otherwise single native prompt. Collision/invalid data exits non-zero.
- `import` / `import-markdown` / `import-markdown-many` propagate
  `PromptValidationError` and do not overwrite.
- `backup`, `restore`, `validate`, `--overwrite` wired to the safe core.

## 3. GUI

`src/promptforge/_gui_app.py`

- Load errors surfaced in status bar + logs (`get_load_errors`), not hidden.
- `_save_geometry`: atomic write + backup.
- `_save_favorites`: atomic + backup; corrupt file refuses silent rewrite.
- `_delete_prompt` dialog now states that a backup is kept (it is not
  "cannot be undone"). `_show_about` no longer calls the app a "prompt
  engineering toolkit".
- `_export_prompt` / `_bulk_export`: no silent overwrite, atomic.
- `_duplicate_prompt`: generates a genuinely free `_copyN` id.
- `_migrate_legacy_user_files`: non-destructive, atomic, no-overwrite.

`src/promptforge/editor.py`

- New prompt duplicate id: explicit confirmation + safe replace (with backup).
- Rename of existing prompt onto another prompt's id: **blocked before save**
  with a clear "Duplicate ID" message; the other prompt is never overwritten.
- Id and category validated before disk access; Windows reserved ids produce a
  clear "Invalid ID" dialog instead of a generic "Save Error".

`src/promptforge/generator.py`

- `_suggest_id` avoids Windows reserved names (`CON` → `con_prompt`).
- `save_to_library` uses atomic no-overwrite write; `_counter` for collisions.

## 4. Packaging / metadata

- `pyproject.toml` description corrected (no "prompt engineering toolkit");
  version intentionally unchanged at `0.2.1`.
- `MANIFEST.in`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, CI workflow present.

## 5. Automated evidence (this environment, final state)

- `compileall`: OK.
- `ruff check src tests`: `All checks passed!`
- Targeted integrity suite `tests/test_data_integrity_v030.py`: **54 passed**.
- Full suite, PySide6 6.12.1 (offscreen): **209 passed, 4 skipped**.
- Full suite, PySide6 6.6.0 minimum (offscreen): **209 passed, 4 skipped**.

New coverage added in this change set: CLI `backup`/`restore`/`validate`,
manifest and favorites-hash tampering detection, restore refusing an existing
target, advisory write-lock contention, CLI Markdown/JSON export refusing
overwrite until `--overwrite`, GUI export and bulk-export collision refusal with
no partial output, GUI editor rename blocked before write, GUI `_copyN`
duplication, GUI favorites/geometry isolation through `PROMPTFORGE_DATA_DIR`,
and corrupt GUI favorites never silently rewritten.

## 6. Deliberate non-claims

- No full inter-process atomicity.
- No lossless Markdown round-trip.
- No GUI import.
- No physical Windows 11 / min Qt / lifecycle / installer qualification yet.
