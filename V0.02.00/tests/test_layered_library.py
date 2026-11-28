"""Tests for layered library storage (bundled read-only + user writable)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from promptforge.core.library import PromptLibrary, PromptValidationError
from promptforge.core.models import LLMVariant, Prompt
from promptforge.core.paths import user_cache_dir, user_config_dir, user_data_dir

PACKAGED_PROMPTS = Path(__file__).resolve().parents[1] / "src" / "promptforge" / "assets" / "library" / "prompts"
if not any(PACKAGED_PROMPTS.rglob("*.json")):
    pytest.skip("No bundled prompts (code-only public distribution)", allow_module_level=True)


def _make_prompt(pid="user_prompt", category="dev"):
    return Prompt(
        id=pid,
        title="User Prompt",
        category=category,
        function="review",
        description="d",
        variants={"claude": LLMVariant(llm="claude", prompt="Hello {{X}}")},
    )


def test_default_paths_respect_env(monkeypatch, tmp_path):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_CACHE_DIR", str(tmp_path / "cache"))
    assert user_data_dir() == tmp_path / "data"
    assert user_config_dir() == tmp_path / "cfg"
    assert user_cache_dir() == tmp_path / "cache"


def test_layered_mode_loads_bundled_and_user(monkeypatch, tmp_path):
    # Use real bundled dir; user dir empty
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    assert lib.total_prompts >= 86
    assert lib._single_dir_mode is False
    assert lib.prompts_dir == tmp_path / "data" / "library" / "prompts"


def test_user_save_does_not_write_bundled(monkeypatch, tmp_path):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    bundled_before = {str(p) for p in lib.bundled_prompts_dir.rglob("*.json")}
    p = _make_prompt()
    lib.save_prompt(p)
    bundled_after = {str(p) for p in lib.bundled_prompts_dir.rglob("*.json")}
    assert bundled_before == bundled_after
    user_file = tmp_path / "data" / "library" / "prompts" / "dev" / "user_prompt.json"
    assert user_file.is_file()
    assert lib.get_prompt("user_prompt") is not None


def test_user_override_shadows_bundled(monkeypatch, tmp_path):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    base = lib.get_prompt("code_review")
    assert base is not None
    override = Prompt(
        id=base.id,
        title="Overridden",
        category=base.category,
        function=base.function,
        description=base.description,
        variants=base.variants,
    )
    lib.save_prompt(override)
    lib.reload()
    assert lib.get_prompt("code_review").title == "Overridden"
    # bundled file unchanged
    bundled = lib.bundled_prompts_dir / base.category / f"{base.id}.json"
    assert json.loads(bundled.read_text(encoding="utf-8"))["title"] != "Overridden"


def test_delete_bundled_prompt_is_rejected(monkeypatch, tmp_path):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    with pytest.raises(PromptValidationError):
        lib.delete_prompt("code_review")
    assert lib.get_prompt("code_review") is not None


def test_explicit_library_dir_is_single_dir_compat(tmp_path, library_dir):
    lib = PromptLibrary(library_dir)
    assert lib._single_dir_mode is True
    assert lib.library_dir == library_dir
    assert lib.prompts_dir == library_dir / "prompts"
    p = _make_prompt(pid="compat_test")
    lib.save_prompt(p)
    assert (library_dir / "prompts" / "dev" / "compat_test.json").is_file()
