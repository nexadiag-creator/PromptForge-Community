# PromptForge — Architecture & data integrity (v0.3.x working notes)

> **Working document (historical context).** Updated for v0.3.0 pre-release status where noted; some sections describe earlier 0.3.0-dev decisions. For current release status see `RELEASE_NOTES_0.3.0.md` and `PROMPTFORGE_V030_RELEASE_READINESS.md`.


> Historical note (early 0.3.x working draft): metadata/versioning decisions described below reflect that stage. For current published pre-release status see `RELEASE_NOTES_0.3.0.md`.

## Core rule
**No silent data loss.** Every creation, edit, rename, import, replacement, deletion, export, migration, backup and restoration must preserve data unless explicit safe intent. Unknown/corrupt data is reported, never silently injected or reset.

## Central policy (`promptforge.core.integrity` + `PromptLibrary`)
- **Create**: `save_prompt(..., overwrite=False)`, `save_prompt_json(..., overwrite=False)`, `create_prompt`, `create_new_prompt`, `save_to_library` (no replace; `_counter`, not silent).
- **Edit**: `replace_prompt` explicit, rename-collision refused, backup, write-first, remove old writable after success, bundled read-only preserved. `update_prompt`.
- **Explicit overwrite**: `overwrite=True` only intentional; backup where supported; **not silent**.
- **Delete**: `delete_prompt(..., category=None, backup=True)`, ambiguous duplicate id refused, backup, reload verify, bundled not deleted, no silent success.
- **Identity**: `_validate_slug`, no `..`,`/`,`\`, safe slug, **Windows reserved CON/PRN/AUX/NUL/COM1-9/LPT1-9** case/extension variants. `_resolve_within`. 
- **Duplicate id**: conservative no duplicate creation; ambiguous duplicates reported; delete category explicit. Loading duplicate reports/ignores rather than silently claiming. 
- **Atomic write**: `.tmp→replace`, unique temp, no temp residue, `os.fsync` in `integrity.atomic_write_*`. **Atomic write != logical collision protection.**
- **Concurrency**: best-effort pre/post recheck; **no full inter-process locking or distributed transaction claimed**. External concurrent writer reserve.
- **Validation**: `_load_prompt_json` strict object types, `_expect_str`, `_expect_str_list`, non-empty variants, `_validate_slug`, unknown fields/variant fields rejected, corrupt JSON `_load_errors`, `get_load_errors`, no silent `None`. `_load_prompt_md` Markdown is not strict schema; native JSON is lossless.
- **Invalid import**: explicit `PromptValidationError`, invalid UTF-8 not `None`, missing file, unsafe category/slug, collision before write, no partial silent. `_load_prompt_md` malformed Markdown policy documented; native JSON strict.

## Import/export
- **Markdown/TXT**: readable, **not full-fidelity**; `import_markdown` collision + invalid UTF-8; `export_prompts` no silent overwrite + atomic. Markdown honestly documents limitations.
- **Native JSON**: `promptforge-native-json`, `schema_version=1`, `kind`, strict validation, no invented fields, real model + favorites, UTF-8/accents/emoji/special, no truncation. `export_native_json`, `import_native_json`.
- **Batch**: `import_markdown_many`, `migrate_markdown`: prevalidate all, collision check, no partial, rollback created on write error; **not full inter-process atomic**. 
- **Export safe**: no silent overwrite, `overwrite` explicit, `_resolve_within`, `.tmp` cleanup.

## Backup / restore
`backup_library`: writable library + SHA256 manifest + `favorites.json`/`favorites.sha256`, no overwrite; `PROMPTFORGE_BACKUP_DIR` (default `<data>/backups`, never inside the program). `restore_library`: verify prompt and favorites SHA, separate target, no silent overwrite, no live deletion. Per-operation `backup_file`. Backups separate from data/config/program. v0.2.1 unchanged.

## `PROMPTFORGE_DATA_DIR`
User data under `user_data_dir()`, `PROMPTFORGE_DATA_DIR` override; `PROMPTFORGE_CONFIG_DIR`, `PROMPTFORGE_CACHE_DIR`; backups `PROMPTFORGE_BACKUP_DIR`. User `library/prompts`, `favorites.json`, `geometry.json`, backups separate from program. No private prompts packaged. `_migrate_legacy_user_files` non-destructive + atomic no-overwrite.

## `favorites`
Separate `favorites.json` (sibling of `library/`), validate list[str], corrupt no silent rewrite, atomic + backup. Native JSON export includes `favorites`; import **merges** them without dropping existing entries; a corrupt favorites file aborts import/export instead of being reset. 
## `migrate_markdown`
v0.3.0 uses `prompts_dir`, prevalidates, no silent overwrite, rollback created. 
## `_badge`
Qt HTML `html.escape`, color sanitized. **Production-unused (not called by the GUI); kept + tested.** 
## `save_to_library`
no silent replace, `_counter`, atomic. 
## `replace_prompt` 
safe rename. 
## Test isolation
`tests/conftest.py` forces `PROMPTFORGE_DATA_DIR`, `PROMPTFORGE_CONFIG_DIR`, `PROMPTFORGE_CACHE_DIR` and `PROMPTFORGE_BACKUP_DIR` to a disposable session directory before any test. The automated suite must never read or write the real personal library; tests that need their own root still monkeypatch these variables.

## Concurrency & limits
No claim of full serializability/inter-process lock/rollback of external writers/no full DB. See `PROMPTFORGE_V030_RELEASE_READINESS.md`.
