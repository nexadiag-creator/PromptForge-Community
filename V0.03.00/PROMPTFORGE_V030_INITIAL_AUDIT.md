# PromptForge v0.3.0-dev — Initial Audit (reported defects)

Date: 2026-12-04
Scope: `V0.03.00/` (independent from released `v0.2.1`, `V0.02.00/` unchanged).
Package version remains `0.2.1` until qualification; no push/merge/tag/release.

## Reported defect → status

| # | Reported defect | Status after work | Evidence |
|---|---|---|---|
| 1 | `save_prompt` / `create_prompt` overwrite same id silently | **Fixed (core)** | `save_prompt(overwrite=False)` default refuses; `create_prompt` calls it; test `test_save_prompt_no_silent_overwrite`, `test_save_prompt_json_no_silent_overwrite` |
| 2 | `promptforge import notes.md` replaces existing `notes` | **Fixed (core + CLI)** | `import_markdown` collision check before write; CLI returns exit 1; tests `test_import_markdown_collision_preserves_original`, `test_cli_import_markdown_collision_preserves_original` |
| 3 | Editor rename to another id overwrites it without confirmation | **Fixed (core + GUI guard)** | `replace_prompt` refuses rename collision; editor pre-checks and shows explicit "Duplicate ID" warning before save; test `test_replace_prompt_rename_collision_preserves_both` |
| 4 | Same id in two categories: only one visible; `delete_prompt` returns True but prompt reappears | **Fixed (behavior clarified)** | Duplicate ids in one writable layer reported via `get_load_errors`; `delete_prompt(category=...)` verifies per-category; test `test_delete_prompt_explicit_category_duplicate` |
| 5 | Hand-edited `"title": 123` loads then crashes search | **Fixed (strict loader)** | `_expect_str` rejects; file becomes explicit load error; test `test_title_non_string_is_load_error_not_crash` |
| 6 | Variant key `"Claude"` loads but cannot be saved | **Fixed (strict loader)** | `_validate_slug` rejects uppercase key at load; explicit load error; test `test_variant_key_uppercase_load_error` |
| 7 | Windows reserved names accepted (`con`, `nul`, `aux`, `com1`, `lpt1`, `prn`) | **Fixed (validation) / physical FS not re-tested** | `_validate_slug` rejects reserved stems incl. case/extension; generator avoids reserved ids; test `test_windows_reserved_names_rejected`, `test_save_prompt_rejects_reserved_id`, `test_generator_avoids_windows_reserved_id` |
| 8 | Export overwrites existing target files | **Fixed** | `export_prompts` / `export_native_json` prevalidate all targets, refuse by default; tests `test_export_prevalidation_no_partial` |
| 9 | `migrate_markdown` ignores `prompts_dir`, instantiates a library per file | **Fixed** | Uses `prompts_dir`, validates, prevalidates, rolls back created files |
| 10 | `favorites.json` written without temp file | **Fixed** | Atomic write + backup; corrupt file refuses silent rewrite |
| 11 | `pyproject.toml` description still "prompt engineering toolkit" | **Fixed** | Description now states local-first prompt library with data-integrity safeguards |
| 12 | Qualification must include data-loss scenarios, not only launch/restart | **Addressed in plan + automated tests; physical GUI still pending** | See `PROMPTFORGE_V030_QUALIFICATION_REPORT.md` |
| 13 | Native JSON export/import did not actually carry favorites end-to-end | **Fixed** | CLI export includes favorites; import merges them; corrupt favorites abort; tests dedicated |
| 14 | Backup omitted `favorites.json`; restore had no favorites hash | **Fixed** | Backup includes `favorites.json` + SHA256; restore verifies and copies it |
| 15 | Tests could theoretically touch the real user library | **Fixed (safety net)** | `tests/conftest.py` forces disposable data/config/cache/backup roots; isolation asserted by a test |

## Remaining honest reserves

- Physical Windows 10/11 GUI qualification is **not done** in this environment.
- Minimum supported Qt (`PySide6 >= 6.6`) runtime qualification is **not confirmed** here (offscreen only if run).
- Full inter-process atomicity / serializability is **not claimed**; only a best-effort advisory lock + recheck.
- Markdown is **not** a lossless backup format; native JSON is the fidelity path.
- GUI import (Markdown/JSON) **is available** (Data ▸ Import) and offscreen-tested; physical GUI not qualified.
- `v0.3.0` metadata bump deliberately **not** applied.
