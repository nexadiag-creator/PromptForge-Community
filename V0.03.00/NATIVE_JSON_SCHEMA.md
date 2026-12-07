# Native JSON Schema — PromptForge v0.3.0-dev

`kind`: `promptforge-native-json`
`schema_version`: `1`

## No invented fields
Real model inventoried. No fictitious provider metadata. Provider label = `variants.*.llm`. Organizational only; no LLM calls/API keys.

## Single prompt
```json
{
  "schema_version": 1,
  "kind": "promptforge-native-json",
  "prompt": {
    "id": "x",
    "title": "Cafétéria 💡",
    "category": "dev",
    "function": "general",
    "description": "",
    "context": "",
    "source": "",
    "tags": [],
    "variables": [],
    "expected_result": "",
    "variants": {
      "claude": {
        "llm": "claude",
        "prompt": "...",
        "notes": "",
        "system_prompt": ""
      }
    }
  },
  "favorites": ["x"]
}
```
## Fields
`id,title,category,function,description,context,source,tags,variables,expected_result,variants`, `variants.*.llm/prompt/notes/system_prompt`, `favorites`.
## Validation
- strict types, required, no unknown prompt/variant fields, no empty variants, `_validate_slug`, `schema_version`, `kind`, UTF-8 JSON, `PromptValidationError`, no silent `None`.
- `_load_prompt_json` for internal prompt files similarly strict; corrupted `_load_errors`.
## Compatibility/migration
- v0.3.0 native v1; **not** reuse released v0.2.1 schema silently; migration explicit. `migrate_markdown`, backups. `schema_version`. `_migrate_legacy_user_files`. Markdown not native lossless.
## Bundle `single_file`
`kind=promptforge-native-json-bundle`, `schema_version=1`, `prompts`, `favorites`, no silent overwrite. `promptforge json-import` detects the bundle kind and imports it; collisions abort before any write.
## Favorites on import
A single-prompt or bundle import **merges** `favorites` into the existing `favorites.json` (never drops existing entries). A corrupt `favorites.json` aborts the import instead of being silently reset.
## Backup manifest
`manifest.json` `relpath,size,sha256`; restore verifies it. `backup_library` also copies `favorites.json` + `favorites.sha256`; restore verifies the favorites hash and copies it alongside the restored prompts.
