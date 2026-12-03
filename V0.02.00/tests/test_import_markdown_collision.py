"""Regression tests: import_markdown must never silently overwrite.

Mission 4 / M3B-COLLISION-IMPORT-MARKDOWN-001.
A single Markdown import must not destroy an already-present prompt.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from promptforge import PromptLibrary
from promptforge.core.library import PromptValidationError
from promptforge.core.models import LLMVariant, Prompt

COLLIDING_MD = (
    "# INJECTED TITLE\n\n> injected desc\n\n## Prompt\n\n"
    "INJECTED VARIANT\n\n## Expected Result\n\ninjected exp\n"
)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _original(pid: str = "prompt_a", category: str = "dev") -> Prompt:
    return Prompt(
        id=pid,
        title="ORIGINAL TITLE",
        description="original body",
        category=category,
        function="plan",
        context="origctx",
        source="origsrc",
        tags=["orig"],
        expected_result="orig exp",
        variables=[],
        variants={
            "claude": LLMVariant(
                llm="claude", prompt="ORIGINAL VARIANT", notes="orig", system_prompt="origsys"
            )
        },
    )


def _user_prompts(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.json") if p.is_file())


def _no_tmp(root: Path) -> bool:
    return list(root.rglob("*.tmp")) == []


# ---- D1: id + category collision refused, original intact ----
def test_import_markdown_refuses_id_category_collision_and_preserves_original(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    lib.save_prompt(_original())
    target = next(libdir.rglob("prompt_a.json"))
    before_bytes = target.read_bytes()
    before_sha = _sha(target)
    before_count = len(_user_prompts(libdir))

    md = tmp_path / "prompt_a.md"
    md.write_text(COLLIDING_MD, encoding="utf-8")

    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(md, category="dev")

    lib.reload()
    assert target.exists()
    assert target.read_bytes() == before_bytes
    assert _sha(target) == before_sha
    assert len(_user_prompts(libdir)) == before_count
    assert _no_tmp(libdir)
    p = lib.get_prompt("prompt_a")
    assert p is not None
    assert p.title == "ORIGINAL TITLE"
    assert p.description == "original body"
    assert p.category == "dev"
    assert p.function == "plan"
    assert p.context == "origctx"
    assert p.source == "origsrc"
    assert p.tags == ["orig"]
    assert p.expected_result == "orig exp"
    assert p.variants["claude"].prompt == "ORIGINAL VARIANT"
    assert p.variants["claude"].notes == "orig"
    assert p.variants["claude"].system_prompt == "origsys"


# ---- D2: same id, different category (defined policy, no silent effect) ----
def test_import_markdown_same_id_different_category_is_refused_and_preserves_original(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    lib.save_prompt(_original(category="dev"))
    target = next(libdir.rglob("prompt_a.json"))
    before_bytes = target.read_bytes()
    before_count = len(_user_prompts(libdir))

    md = tmp_path / "prompt_a.md"
    md.write_text(COLLIDING_MD, encoding="utf-8")

    # Policy: any existing id is a collision; refuse, never silently shadow/duplicate.
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(md, category="gen")

    lib.reload()
    assert target.read_bytes() == before_bytes
    assert len(_user_prompts(libdir)) == before_count
    assert not (libdir / "prompts" / "gen" / "prompt_a.json").exists()
    assert _no_tmp(libdir)
    assert lib.get_prompt("prompt_a").category == "dev"


# ---- D3: import without collision still works ----
def test_import_markdown_without_collision_still_works(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    md = tmp_path / "new_prompt.md"
    md.write_text("# New Prompt\n\n## Prompt\n\nBody\n", encoding="utf-8")
    p = lib.import_markdown(md, category="dev")
    assert p is not None
    assert p.id == "new_prompt"
    assert lib.get_prompt("new_prompt") is not None
    assert _no_tmp(libdir)


# ---- D4: no partial effects; no silent overwrite in sequences ----
def test_import_markdown_sequence_does_not_overwrite_preexisting(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    lib.save_prompt(_original())  # pre-existing 'prompt_a' in 'dev'
    target = next(libdir.rglob("prompt_a.json"))
    before_bytes = target.read_bytes()

    a = tmp_path / "a_new.md"
    a.write_text("# A\n\n## Prompt\n\nA\n", encoding="utf-8")
    colliding = tmp_path / "prompt_a.md"
    colliding.write_text(COLLIDING_MD, encoding="utf-8")
    b = tmp_path / "b_new.md"
    b.write_text("# B\n\n## Prompt\n\nB\n", encoding="utf-8")

    # collision at start
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(colliding, category="dev")
    assert target.read_bytes() == before_bytes
    # a non-colliding import still works
    lib.import_markdown(a, category="dev")
    # collision still refused; original intact
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(colliding, category="dev")
    assert target.read_bytes() == before_bytes
    lib.import_markdown(b, category="dev")
    lib.reload()
    assert target.read_bytes() == before_bytes
    assert lib.get_prompt("prompt_a").title == "ORIGINAL TITLE"
    assert _no_tmp(libdir)
    # NOTE: import_markdown imports one file; no multi-file atomic API.
    # No multi-file call was used; pre-existing prompt was never overwritten.


# ---- D5: re-import same file does not destroy first import ----
def test_reimport_same_file_does_not_destroy_first_import(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    md = tmp_path / "dup.md"
    md.write_text("# Dup\n\n## Prompt\n\nFirst\n", encoding="utf-8")
    first = lib.import_markdown(md, category="dev")
    assert first is not None
    target = next(libdir.rglob("dup.json"))
    before_bytes = target.read_bytes()
    before_sha = _sha(target)

    md.write_text("# Dup\n\n## Prompt\n\nSecond\n", encoding="utf-8")  # change file content
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(md, category="dev")
    lib.reload()
    assert target.read_bytes() == before_bytes
    assert _sha(target) == before_sha
    assert lib.get_prompt("dup").variants["claude"].prompt.strip() == "First"
    assert _no_tmp(libdir)


# ---- D6: persistence after refused collision ----
def test_refused_collision_persists_original_after_reload(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    lib.save_prompt(_original())
    target = next(libdir.rglob("prompt_a.json"))
    before_sha = _sha(target)
    md = tmp_path / "prompt_a.md"
    md.write_text(COLLIDING_MD, encoding="utf-8")
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(md, category="dev")
    # reload in a fresh instance
    lib2 = PromptLibrary(user_library_dir=libdir)
    assert _sha(target) == before_sha
    p = lib2.get_prompt("prompt_a")
    assert p.title == "ORIGINAL TITLE"
    assert p.variants["claude"].prompt == "ORIGINAL VARIANT"
    assert _no_tmp(libdir)


# ---- D7: no orphan .tmp / incomplete files on success or refusal ----
def test_no_tmp_orphans_on_success_or_refusal(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    lib.save_prompt(_original())
    md = tmp_path / "prompt_a.md"
    md.write_text(COLLIDING_MD, encoding="utf-8")
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(md, category="dev")
    assert _no_tmp(libdir)
    # successful import also leaves no .tmp
    ok = tmp_path / "ok.md"
    ok.write_text("# Ok\n\n## Prompt\n\nx\n", encoding="utf-8")
    lib.import_markdown(ok, category="dev")
    assert _no_tmp(libdir)


# ---- D8: regressions — save_prompt / replace_prompt unaffected ----
def test_save_prompt_still_updates_and_replace_prompt_is_explicit(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    lib.save_prompt(_original())
    target = next(libdir.rglob("prompt_a.json"))
    # save_prompt remains able to update/overwrite explicitly (editing path)
    edited = _original()
    edited.title = "EDITED"
    lib.save_prompt(edited)
    assert lib.get_prompt("prompt_a").title == "EDITED"
    # replace_prompt explicit replacement still works
    repl = _original()
    repl.title = "REPLACED"
    lib.replace_prompt(edited, repl)
    assert lib.get_prompt("prompt_a").title == "REPLACED"
    assert target.exists()
    assert _no_tmp(libdir)
    # slug validation still applies
    with pytest.raises(PromptValidationError):
        lib.save_prompt(_original(pid="bad id"))


def test_import_markdown_still_rejects_unsafe_category_and_missing(tmp_path: Path):
    libdir = tmp_path / "library"
    lib = PromptLibrary(user_library_dir=libdir)
    md = tmp_path / "x.md"
    md.write_text("# T\n\n## Prompt\n\nx\n", encoding="utf-8")
    with pytest.raises(PromptValidationError):
        lib.import_markdown(md, category="../../evil")
    with pytest.raises(PromptValidationError):
        lib.import_markdown(tmp_path / "missing.md", category="dev")
    assert _no_tmp(libdir)
