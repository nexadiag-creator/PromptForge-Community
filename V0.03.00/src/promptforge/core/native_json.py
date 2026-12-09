"""Native versioned JSON schema for PromptForge v0.3.0.

Lossless for the real Prompt/LLMVariant model + favorites. Not inventing
provider metadata: provider label is `variants.*.llm`. Unknown fields are
rejected by strict validation. Markdown is NOT a lossless backup.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from promptforge.core.library import PromptValidationError, _validate_slug
from promptforge.core.models import LLMVariant, Prompt

SCHEMA_VERSION = 1
KIND = "promptforge-native-json"

# Same 2 MiB ceiling as prompt JSON/Markdown (DoS guard). Native single files
# and bundles are read whole, so the size is checked before any read.
MAX_NATIVE_JSON_BYTES = 2 * 1024 * 1024

# Real persisted model fields (inventoried; no fictitious fields).
PROMPT_FIELDS = {
    "id", "title", "category", "function", "description", "context", "source",
    "tags", "variants", "expected_result", "variables",
}
VARIANT_FIELDS = {"llm", "prompt", "notes", "system_prompt", "name"}


def _str(v: Any, field: str, *, allow_empty: bool = True) -> str:
    if not isinstance(v, str):
        raise PromptValidationError(f"{field} must be a string")
    if not allow_empty and v == "":
        raise PromptValidationError(f"{field} must not be empty")
    return v


def _str_list(v: Any, field: str) -> list[str]:
    if v is None:
        return []
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        raise PromptValidationError(f"{field} must be a list of strings")
    return list(v)


def prompt_to_native(p: Prompt, *, favorites: set[str] | list[str] | None = None) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": KIND,
        "prompt": {
            "id": _validate_slug(p.id, field="id"),
            "title": _str(p.title, "title"),
            "category": _validate_slug(p.category, field="category"),
            "function": _str(p.function or "general", "function", allow_empty=False),
            "description": _str(p.description, "description"),
            "context": _str(p.context, "context"),
            "source": _str(p.source, "source"),
            "tags": _str_list(p.tags, "tags"),
            "variables": _str_list(p.variables, "variables"),
            "expected_result": _str(p.expected_result, "expected_result"),
            "variants": {
                _validate_slug(k, field="variant key"): {
                    **{"llm": _validate_slug(v.llm, field="variant.llm")},
                    **({"name": _str(getattr(v, "name", ""), "variant.name")} if str(getattr(v, "name", "") or "").strip() else {}),
                    "prompt": _str(v.prompt, "variant.prompt"),
                    "notes": _str(v.notes, "variant.notes"),
                    "system_prompt": _str(v.system_prompt, "variant.system_prompt"),
                }
                for k, v in p.variants.items()
            },
        },
        "favorites": sorted(str(x) for x in (favorites or [])),
    }


def native_to_prompt(data: dict[str, Any]) -> tuple[Prompt, set[str]]:
    if not isinstance(data, dict):
        raise PromptValidationError("native JSON must be an object")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise PromptValidationError(f"unsupported schema_version: {data.get('schema_version')!r}")
    if data.get("kind") != KIND:
        raise PromptValidationError(f"invalid kind: {data.get('kind')!r}")
    raw = data.get("prompt")
    if not isinstance(raw, dict):
        raise PromptValidationError("prompt must be an object")
    unknown = set(raw) - PROMPT_FIELDS
    if unknown:
        raise PromptValidationError(f"unknown prompt fields: {sorted(unknown)}")
    # required fields
    for req in ("id", "title", "category", "function", "variants"):
        if req not in raw:
            raise PromptValidationError(f"missing field: {req}")
    pid = _validate_slug(_str(raw["id"], "id", allow_empty=False), field="id")
    cat = _validate_slug(_str(raw["category"], "category", allow_empty=False), field="category")
    fn = _str(raw["function"] or "general", "function", allow_empty=False)
    variants_raw = raw["variants"]
    if not isinstance(variants_raw, dict) or not variants_raw:
        raise PromptValidationError("variants must be a non-empty object")
    variants: dict[str, LLMVariant] = {}
    for k, v in variants_raw.items():
        key = _validate_slug(k, field="variant key")
        if not isinstance(v, dict):
            raise PromptValidationError(f"variant {k!r} must be an object")
        unk = set(v) - VARIANT_FIELDS
        if unk:
            raise PromptValidationError(f"unknown variant fields: {sorted(unk)}")
        variants[key] = LLMVariant(
            llm=_validate_slug(_str(v.get("llm", key), "variant.llm", allow_empty=False), field="variant.llm"),
            name=_str(v.get("name", ""), "variant.name"),
            prompt=_str(v.get("prompt", ""), "variant.prompt"),
            notes=_str(v.get("notes", ""), "variant.notes"),
            system_prompt=_str(v.get("system_prompt", ""), "variant.system_prompt"),
        )
    p = Prompt(
        id=pid,
        title=_str(raw["title"], "title", allow_empty=False),
        category=cat,
        function=fn,
        description=_str(raw.get("description", ""), "description"),
        context=_str(raw.get("context", ""), "context"),
        source=_str(raw.get("source", ""), "source"),
        tags=_str_list(raw.get("tags", []), "tags"),
        variables=_str_list(raw.get("variables", []), "variables"),
        expected_result=_str(raw.get("expected_result", ""), "expected_result"),
        variants=variants,
    )
    favs = data.get("favorites", [])
    if not isinstance(favs, list) or not all(isinstance(x, str) for x in favs):
        raise PromptValidationError("favorites must be a list of strings")
    return p, set(favs)


def native_bundle_to_prompts(data: dict[str, Any]) -> tuple[list[Prompt], set[str]]:
    """Parse `promptforge-native-json-bundle` (schema v1). No silent partial."""
    if not isinstance(data, dict):
        raise PromptValidationError("bundle must be an object")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise PromptValidationError(f"unsupported schema_version: {data.get('schema_version')!r}")
    if data.get("kind") != "promptforge-native-json-bundle":
        raise PromptValidationError(f"invalid kind: {data.get('kind')!r}")
    raw = data.get("prompts")
    if not isinstance(raw, list):
        raise PromptValidationError("prompts must be a list")
    prompts: list[Prompt] = []
    for item in raw:
        # each item is a full native `promptforge-native-json` object
        if not isinstance(item, dict):
            raise PromptValidationError("bundle prompts must be native prompt objects")
        p, _ = native_to_prompt(item)
        prompts.append(p)
    favs = data.get("favorites", [])
    if not isinstance(favs, list) or not all(isinstance(x, str) for x in favs):
        raise PromptValidationError("favorites must be a list of strings")
    return prompts, set(favs)


def validate_native_json(path: Path) -> tuple[Prompt, set[str]]:
    path = Path(path)
    if not path.is_file():
        raise PromptValidationError(f"native JSON not found: {path}")
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise PromptValidationError(f"cannot read native JSON: {path}") from exc
    if size > MAX_NATIVE_JSON_BYTES:
        raise PromptValidationError(
            f"File too large: {path.name} ({size} bytes > {MAX_NATIVE_JSON_BYTES} bytes maximum)"
        )
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise PromptValidationError(f"invalid UTF-8 in {path}: {exc}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise PromptValidationError(f"invalid JSON in {path}: {exc}") from exc
    return native_to_prompt(data)
