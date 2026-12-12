from __future__ import annotations

import json
from pathlib import Path

import pytest

from promptforge.core.library import PromptLibrary, PromptValidationError
from promptforge.core.models import LLMVariant, Prompt
from promptforge.core.native_json import native_to_prompt


def _lib(tmp_path: Path, monkeypatch) -> PromptLibrary:
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    (tmp_path / "cfg").mkdir(parents=True, exist_ok=True)
    (tmp_path / "bak").mkdir(parents=True, exist_ok=True)
    return PromptLibrary()


def test_legacy_library_with_empty_name_field_loads(tmp_path: Path, monkeypatch) -> None:
    # Defensive: a file containing name="" (explicit empty) must load cleanly.
    lib = _lib(tmp_path, monkeypatch)
    prompts_dir = tmp_path / "data" / "library" / "prompts" / "compat"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "id": "legacy-empty-name",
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
            "claude": {"llm": "claude", "prompt": "P", "notes": "", "system_prompt": "", "name": ""}
        },
    }
    (prompts_dir / "legacy-empty-name.json").write_text(json.dumps(payload), encoding="utf-8")
    lib.reload()
    got = lib.get_prompt("legacy-empty-name")
    assert got is not None
    assert got.variants["claude"].name == ""


def test_unknown_variant_field_is_rejected_on_load(tmp_path: Path, monkeypatch) -> None:
    # Documents incompatibility contract: unknown variant fields are rejected.
    # This is why libraries using newer fields (e.g. 'name') can be unreadable by older readers,
    # and why readers must reject truly unknown fields explicitly.
    lib = _lib(tmp_path, monkeypatch)
    prompts_dir = tmp_path / "data" / "library" / "prompts" / "compat"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "id": "bad-unknown-field",
        "title": "Bad",
        "category": "compat",
        "function": "test",
        "description": "",
        "context": "",
        "source": "",
        "tags": [],
        "expected_result": "",
        "variables": [],
        "variants": {
            "claude": {"llm": "claude", "prompt": "P", "notes": "", "system_prompt": "", "future_field": "x"}
        },
    }
    (prompts_dir / "bad-unknown-field.json").write_text(json.dumps(payload), encoding="utf-8")
    lib.reload()
    assert lib.get_prompt("bad-unknown-field") is None
    assert any("unknown variant fields" in err for err in lib.get_load_errors())


def test_native_unknown_variant_field_is_rejected() -> None:
    obj = {
        "schema_version": 1,
        "kind": "promptforge-native-json",
        "prompt": {
            "id": "native-bad",
            "title": "Native bad",
            "category": "compat",
            "function": "test",
            "description": "",
            "context": "",
            "source": "",
            "tags": [],
            "variables": [],
            "expected_result": "",
            "variants": {"claude": {"llm": "claude", "prompt": "P", "notes": "", "system_prompt": "", "future_field": "x"}},
        },
        "favorites": [],
    }
    with pytest.raises(PromptValidationError):
        native_to_prompt(obj)


def test_failed_save_does_not_overwrite_existing_valid_file(tmp_path: Path, monkeypatch) -> None:
    # Data safety: a failed save must not corrupt an existing valid prompt file.
    lib = _lib(tmp_path, monkeypatch)
    prompts_dir = tmp_path / "data" / "library" / "prompts" / "compat"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    valid = {
        "id": "keep-me",
        "title": "Keep",
        "category": "compat",
        "function": "test",
        "description": "",
        "context": "",
        "source": "",
        "tags": [],
        "expected_result": "",
        "variables": [],
        "variants": {"claude": {"llm": "claude", "prompt": "SAFE", "notes": "", "system_prompt": ""}},
    }
    p = prompts_dir / "keep-me.json"
    p.write_text(json.dumps(valid, ensure_ascii=False, indent=2), encoding="utf-8")
    lib.reload()
    before = p.read_text(encoding="utf-8")

    broken = Prompt(
        id="Bad Id",  # invalid slug -> validation error before overwrite
        title="Broken",
        category="compat",
        function="test",
        variants={"claude": LLMVariant(llm="claude", prompt="UNSAFE")},
    )
    with pytest.raises(PromptValidationError):
        lib.save_prompt(broken, overwrite=True)

    after = p.read_text(encoding="utf-8")
    assert after == before
    assert json.loads(after)["variants"]["claude"]["prompt"] == "SAFE"
