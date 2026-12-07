# GUI / CLI / Core Matrix — PromptForge v0.3.0-dev

| Feature | GUI v0.3.0-dev | CLI | Core | No silent loss |
|---|---|---|---|---|
| Create prompt | `+ New Prompt`, editor safe `save_prompt`; duplicate confirm + `replace_prompt` | `create_prompt` core / no CLI `create`; `json-import` safe | `save_prompt`, `create_prompt`, `create_new_prompt`, `save_prompt_json` | no silent overwrite; explicit `replace_prompt`; backup |
| Edit/save | `PromptEditor.replace_prompt`; live widgets; `QMessageBox` | `replace_prompt` core; `json-import` collision; `import` collision | `update_prompt` | no silent loss; rename collision refused; backup |
| Duplicate | `_duplicate_prompt` `_copy`, safe `overwrite=False` | `save_to_library` `_counter`; core `_copy` GUI | `save_prompt` | no silent replace; `_copy` collision errors |
| Delete | `_delete_prompt` `QMessageBox.Yes/No`, `delete_prompt`, `Delete`, safe core | no CLI `delete` | `delete_prompt(...backup=True)` | backup; ambiguous duplicate refused; verify reload; no bundled delete |
| Recherche/filtres | search, llm/fn/tags/cat, `current_prompts`, tri | `list`, `search`, `--category`, `--function`, `--llm`, `filter`, `--search` | `filter`, `sort_prompts_for_display` | no data change; filters affect exports |
| Favoris/tri | favoris, `favorites.json`, favoris-first, safe atomic + corrupt no silent rewrite | no CLI favorites | `favorites`, native JSON `favorites` | no silent rewrite; restore |
| Generate | `Generate`, `Auto-Suggest`, `Save to Library` | `generate`, `--save`, `save_to_library` | `generate`, `suggest`, `save_to_library` | no silent replace; `_counter`; no private data |
| Import Markdown | `_import_gui` (Data ▸ Import), safe core, collision refused | `import`, `import-markdown`, `--category`, `migrate_markdown` | `import_markdown` | collision; invalid UTF-8; no partial; not full fidelity |
| Batch import | no GUI batch (use CLI) | `import-markdown-many`, `migrate_markdown` | `import_markdown_many`, `migrate_markdown` | prevalidate; no partial; rollback created; no inter-process claim |
| Export Markdown/TXT | `Export`, `Bulk Export`, filtered `current_prompts`, `.md/.txt`, no silent overwrite + atomic | `export`, `--format md|txt`, `--overwrite`, `--category`, `--function`, `--llm`, `--search` | `export_prompts` | no silent overwrite; `pid_llm`; UTF-8; `Expected Result`; `system_prompt`/`notes`; not lossless |
| Native JSON | GUI not JSON (use CLI); no silent loss | `json-export` includes favorites, `json-import` single+bundle, `--overwrite`, `--file` | `export_native_json`, `import_native_json`, `import_native_json_bundle`, `load_favorites`, `add_favorites` | schema v1; strict; `favorites` merged on import; corrupt favorites abort; no silent overwrite |
| Backup | geometry/favorites safe; no data delete | `backup`, `restore`, `--label`, `--into`, `validate` | `backup_library`, `restore_library`, `backup_file`, SHA | no silent overwrite; prompts+favorites hash; separate target |
| Test isolation | n/a | n/a | `tests/conftest.py` | tests forced to disposable data/config/cache/backup roots; real library never touched |
| Validate | `_show_error`, `_load_errors`, no silent | `validate`, `--version`, `stats`, `pip check` | `_load_prompt_json`, `PromptValidationError`, `_load_errors`, `get_load_errors` | no silent corrupted prompts |
| `migrate_markdown` | no GUI migration | migration helper | uses `prompts_dir`, no silent overwrite | no partial; backup |
| i18n / language | GUI labels honor configured language (FR default / EN); rendered offscreen in both | `lang [fr\|en]` (show/set) | `i18n.get_language`, `set_language`, `t` | no data change; preference in config dir |
| `_badge` | HTML escaped | n/a | `html.escape`, color sanitize | no Qt HTML injection; production-unused (not called by the GUI), kept + tested (`test_badge_escapes_html`) |
| `_gen_save` | safe generated save | `generate --save` | `save_to_library` | no silent replace |
| Data dir | `PROMPTFORGE_DATA_DIR` etc | same env | `user_data_dir`, `PROMPTFORGE_CONFIG_DIR`, `PROMPTFORGE_CACHE_DIR`, `PROMPTFORGE_BACKUP_DIR` | user data separate |

## GUI specifics
- GUI import (Markdown + native JSON) **is** available v0.3.0-dev (Data ▸ Import), tested offscreen (`test_gui_import_gui_markdown`, `test_gui_import_gui_collision_refused`); physical GUI still not requalified.
- Physical GUI **not** requalified for v0.3.0 changes; offscreen tests not physical.
- `_migrate_legacy_user_files`, `_save_geometry`, `_save_favorites`, `_export_prompt`, `_bulk_export`, `_duplicate_prompt`, `_delete_prompt`, `_save`.
- `QFileDialog`, `QFileSystemWatcher`, `QMessageBox`, `_show_error`.
- `_badge` escaped. **Note:** production-unused (not called by the GUI); kept because it is a tested safe-escaping utility.
- `CloseMainWindow` environment reserves not v0.3.0-specific.
