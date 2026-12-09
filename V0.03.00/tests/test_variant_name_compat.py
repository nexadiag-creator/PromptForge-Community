from __future__ import annotations

import json
from pathlib import Path

from promptforge.core.library import PromptLibrary
from promptforge.core.models import LLMVariant, Prompt
from promptforge.core.native_json import native_to_prompt, prompt_to_native


def _lib(tmp_path: Path, monkeypatch) -> PromptLibrary:
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    (tmp_path / "cfg").mkdir(parents=True, exist_ok=True)
    (tmp_path / "bak").mkdir(parents=True, exist_ok=True)
    return PromptLibrary()


def test_031_library_without_name_loads_and_saves_clean(tmp_path: Path, monkeypatch) -> None:
    """(a,b) A 0.3.1-format library (no `name`) loads/saves; no `name` key is written when empty."""
    lib = _lib(tmp_path, monkeypatch)
    prompts_dir = tmp_path / "data" / "library" / "prompts" / "compat"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    legacy = {
        "id": "legacy-no-name",
        "title": "Legacy",
        "category": "compat",
        "function": "test",
        "description": "",
        "context": "",
        "source": "",
        "tags": [],
        "expected_result": "",
        "variables": [],
        "variants": {
            "claude": {"llm": "claude", "prompt": "P", "notes": "", "system_prompt": ""}
        },
    }
    p = prompts_dir / "legacy-no-name.json"
    p.write_text(json.dumps(legacy, ensure_ascii=False, indent=2), encoding="utf-8")

    lib.reload()
    got = lib.get_prompt("legacy-no-name")
    assert got is not None
    assert got.variants["claude"].name == ""

    # save back: must remain 0.3.1-readable (no `name` key when empty)
    lib.save_prompt(got, overwrite=True)
    saved = json.loads(p.read_text(encoding="utf-8"))
    assert "name" not in saved["variants"]["claude"]


def test_named_variant_roundtrip_save_reload_native(tmp_path: Path, monkeypatch) -> None:
    """(c) Named variant roundtrips save/reload + native export/import."""
    lib = _lib(tmp_path, monkeypatch)
    prompt = Prompt(
        id="named-variant",
        title="Named",
        category="compat",
        function="test",
        variants={
            "claude": LLMVariant(llm="claude", prompt="hello", name="Claude court"),
            "chatgpt": LLMVariant(llm="chatgpt", prompt="hi", name=""),
        },
    )
    lib.save_prompt(prompt)

    got = lib.get_prompt("named-variant")
    assert got is not None
    assert got.variants["claude"].name == "Claude court"
    assert got.variants["chatgpt"].name == ""

    # on-disk: only non-empty name is written
    on_disk = json.loads((tmp_path / "data" / "library" / "prompts" / "compat" / "named-variant.json").read_text(encoding="utf-8"))
    assert on_disk["variants"]["claude"]["name"] == "Claude court"
    assert "name" not in on_disk["variants"]["chatgpt"]

    # native roundtrip preserves explicit name
    native = prompt_to_native(got)
    assert native["prompt"]["variants"]["claude"]["name"] == "Claude court"
    assert "name" not in native["prompt"]["variants"]["chatgpt"]
    restored, _favs = native_to_prompt(native)
    assert restored.variants["claude"].name == "Claude court"
    assert restored.variants["chatgpt"].name == ""


def test_native_json_without_name_is_accepted() -> None:
    """(a compat native) native object without `name` remains valid."""
    obj = {
        "schema_version": 1,
        "kind": "promptforge-native-json",
        "prompt": {
            "id": "native-legacy",
            "title": "Native legacy",
            "category": "compat",
            "function": "test",
            "description": "",
            "context": "",
            "source": "",
            "tags": [],
            "variables": [],
            "expected_result": "",
            "variants": {
                "claude": {"llm": "claude", "prompt": "P", "notes": "", "system_prompt": ""}
            },
        },
        "favorites": [],
    }
    p, favs = native_to_prompt(obj)
    assert p.variants["claude"].name == ""
    assert favs == set()
