from pathlib import Path

import pytest

from promptforge import PromptLibrary
from promptforge.core.library import PromptValidationError
from promptforge.core.models import LLMVariant, Prompt


def _valid_prompt(**overrides):
    data = dict(
        id="safe_prompt",
        title="Safe Prompt",
        category="dev",
        function="test",
        description="desc",
        context="ctx",
        source="test",
        tags=["test"],
        variants={"claude": LLMVariant(llm="claude", prompt="hello")},
        expected_result="ok",
        variables=[],
    )
    data.update(overrides)
    return Prompt(**data)


@pytest.mark.parametrize(
    "bad_id",
    ["../evil", "..\\evil", "/abs", "C:\\abs", "a/b", "a\\b", "", " ", "bad id", "bad.id", "évil"],
)
def test_save_prompt_rejects_unsafe_id(library_dir: Path, bad_id: str):
    lib = PromptLibrary(library_dir)
    p = _valid_prompt(id=bad_id)
    with pytest.raises(PromptValidationError):
        lib.save_prompt_json(p, library_dir / "prompts")


@pytest.mark.parametrize(
    "bad_cat",
    ["../evil", "..\\evil", "/abs", "C:\\abs", "a/b", "a\\b", "", " ", "bad cat", "bad.cat"],
)
def test_save_prompt_rejects_unsafe_category(library_dir: Path, bad_cat: str):
    lib = PromptLibrary(library_dir)
    p = _valid_prompt(category=bad_cat)
    with pytest.raises(PromptValidationError):
        lib.save_prompt_json(p, library_dir / "prompts")


def test_save_prompt_rejects_path_traversal_variant_key(library_dir: Path):
    lib = PromptLibrary(library_dir)
    p = _valid_prompt(variants={"../evil": LLMVariant(llm="claude", prompt="x")})
    with pytest.raises(PromptValidationError):
        lib.save_prompt_json(p, library_dir / "prompts")


def test_delete_prompt_rejects_unsafe_id(library_dir: Path):
    lib = PromptLibrary(library_dir)
    with pytest.raises(PromptValidationError):
        lib.delete_prompt("../../etc/passwd")


def test_export_rejects_unsafe_prompt_id(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    p = _valid_prompt(id="../escape")
    with pytest.raises(PromptValidationError):
        lib.export_prompts([p], tmp_path / "out", fmt="md")


def test_export_rejects_unsafe_variant_key(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    p = _valid_prompt(variants={"../evil": LLMVariant(llm="../evil", prompt="x")})
    with pytest.raises(PromptValidationError):
        lib.export_prompts([p], tmp_path / "out", fmt="md")


def test_export_rejects_unknown_format(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    p = lib.get_prompt("code_review")
    if p is None:
        pytest.skip("No bundled prompts (code-only public distribution)")
    with pytest.raises(PromptValidationError):
        lib.export_prompts([p], tmp_path / "out", fmt="exe")


def test_import_markdown_rejects_missing_file(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    with pytest.raises(PromptValidationError):
        lib.import_markdown(tmp_path / "missing.md", category="dev")


def test_import_markdown_rejects_unsafe_category(library_dir: Path, tmp_path: Path):
    md = tmp_path / "p.md"
    md.write_text("# Title\n## Prompt\nHello\n", encoding="utf-8")
    lib = PromptLibrary(library_dir)
    with pytest.raises(PromptValidationError):
        lib.import_markdown(md, category="../../evil")


def test_import_markdown_rejects_oversized_file(library_dir: Path, tmp_path: Path):
    from promptforge.core.library import MAX_PROMPT_MD_BYTES

    md = tmp_path / "big.md"
    md.write_bytes(b"# T\n## Prompt\n" + b"a" * (MAX_PROMPT_MD_BYTES + 16))
    lib = PromptLibrary(library_dir)
    with pytest.raises(PromptValidationError):
        lib.import_markdown(md, category="dev")


def test_import_markdown_rejects_invalid_utf8(library_dir: Path, tmp_path: Path):
    md = tmp_path / "bad.md"
    md.write_bytes(b"# T\n## Prompt\n\xff\xfe\n")
    lib = PromptLibrary(library_dir)
    with pytest.raises(PromptValidationError):
        lib.import_markdown(md, category="dev")


def test_create_prompt_rejects_unsafe_id(library_dir: Path):
    lib = PromptLibrary(library_dir)
    with pytest.raises(PromptValidationError):
        lib.create_prompt({
            "id": "../evil",
            "title": "T",
            "category": "dev",
            "function": "test",
            "variants": {"claude": {"llm": "claude", "prompt": "x", "notes": "", "system_prompt": ""}},
        })


def test_create_prompt_rejects_non_dict(library_dir: Path):
    lib = PromptLibrary(library_dir)
    with pytest.raises(PromptValidationError):
        lib.create_prompt(["not", "a", "dict"])  # type: ignore[arg-type]


def test_save_prompt_stays_inside_prompts_dir(library_dir: Path):
    lib = PromptLibrary(library_dir)
    p = _valid_prompt(id="safe_inside")
    lib.save_prompt_json(p, library_dir / "prompts")
    expected = (library_dir / "prompts" / "dev" / "safe_inside.json").resolve()
    assert expected.is_file()
    prompts_root = (library_dir / "prompts").resolve()
    assert expected.relative_to(prompts_root)


def test_export_stays_inside_output_dir(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    p = _valid_prompt()
    out = tmp_path / "out"
    count = lib.export_prompts([p], out, fmt="md")
    assert count == 1
    files = list(out.iterdir())
    assert len(files) == 1
    assert files[0].resolve().relative_to(out.resolve())
