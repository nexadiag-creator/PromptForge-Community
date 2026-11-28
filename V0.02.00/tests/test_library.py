import json
from pathlib import Path

import pytest

from promptforge import PromptLibrary
from promptforge.core.models import LLMVariant, Prompt

PACKAGED_PROMPTS = Path(__file__).resolve().parents[1] / "src" / "promptforge" / "assets" / "library" / "prompts"
if not any(PACKAGED_PROMPTS.rglob("*.json")):
    pytest.skip("No bundled prompts (code-only public distribution)", allow_module_level=True)

# ── Loading ──────────────────────────────────────────────────────


def test_library_loads(library_dir: Path):
    lib = PromptLibrary(library_dir)
    assert lib.total_prompts > 0


def test_all_categories_present(library_dir: Path):
    lib = PromptLibrary(library_dir)
    cat_ids = {c.id for c in lib.categories}
    for expected in ("dev", "review", "business", "security", "session", "workflow", "database", "gsm", "meta"):
        assert expected in cat_ids, f"Missing category: {expected}"


def test_llms_detected(library_dir: Path):
    lib = PromptLibrary(library_dir)
    assert "claude" in lib.llms
    assert len(lib.llms) >= 3


def test_functions_detected(library_dir: Path):
    lib = PromptLibrary(library_dir)
    fns = lib.functions
    assert "review" in fns or "audit" in fns


def test_load_errors_tracked(library_dir: Path):
    """Library should track malformed JSON files."""
    lib = PromptLibrary(library_dir)
    assert hasattr(lib, "_load_errors")


def test_empty_library_dir_does_not_crash(tmp_path: Path):
    lib = PromptLibrary(tmp_path / "nonexistent_path_xyz")
    assert lib.total_prompts == 0
    assert lib.categories == []


def test_all_prompts_have_required_fields(library_dir: Path):
    lib = PromptLibrary(library_dir)
    for p in lib.all_prompts:
        assert p.id, f"Prompt missing id: {p.title}"
        assert p.title, "Prompt missing title"
        assert p.category, f"Prompt {p.id} missing category"
        assert p.variants, f"Prompt {p.id} has no variants"
        for k, v in p.variants.items():
            assert v.prompt, f"Prompt {p.id} variant {k} has no prompt text"
            assert v.llm == k, f"Prompt {p.id} variant key '{k}' != llm field '{v.llm}'"


def test_all_prompt_ids_unique(library_dir: Path):
    lib = PromptLibrary(library_dir)
    ids = [p.id for p in lib.all_prompts]
    assert len(ids) == len(set(ids)), f"Duplicate IDs: {[i for i in ids if ids.count(i) > 1]}"


def test_library_dir_categories_match_fs(library_dir: Path):
    lib = PromptLibrary(library_dir)
    prompts_dir = library_dir / "prompts"
    fs_cats = {d.name for d in prompts_dir.iterdir() if d.is_dir()}
    lib_cats = {c.id for c in lib.categories}
    for c in fs_cats:
        assert c in lib_cats, f"Category dir '{c}' missing from library categories"


def test_categories_json_counts_are_accurate(library_dir: Path):
    cats_file = library_dir / "categories.json"
    data = json.loads(cats_file.read_text(encoding="utf-8"))
    lib = PromptLibrary(library_dir)
    actual_counts: dict[str, int] = {}
    for p in lib.all_prompts:
        actual_counts[p.category] = actual_counts.get(p.category, 0) + 1
    for entry in data:
        cid = entry["id"]
        declared = entry["count"]
        actual = actual_counts.get(cid, 0)
        assert declared == actual, f"Category '{cid}': declared={declared}, actual={actual}"


# ── Filtering ────────────────────────────────────────────────────


def test_filter_by_category(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(category="review")
    assert len(results) >= 1
    for p in results:
        assert p.category == "review"


def test_filter_by_llm(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(llm="claude")
    assert len(results) > 0
    for p in results:
        assert "claude" in p.variants


def test_filter_by_function(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(function="audit")
    assert len(results) >= 1
    for p in results:
        assert p.function == "audit"


def test_filter_by_search(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(search="security")
    assert len(results) >= 1


def test_filter_by_category_and_llm(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(category="review", llm="claude")
    assert len(results) >= 1


def test_filter_no_match_returns_empty(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(category="nonexistent_cat_xyz")
    assert results == []


def test_filter_all_params_none_returns_all(library_dir: Path):
    lib = PromptLibrary(library_dir)
    all_p = lib.all_prompts
    filtered = lib.filter()
    assert len(filtered) == len(all_p)


def test_filter_by_tags(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(tags=["review"])
    assert len(results) >= 1
    for p in results:
        assert "review" in p.tags


def test_filter_by_multiple_tags(library_dir: Path):
    lib = PromptLibrary(library_dir)
    results = lib.filter(tags=["security", "review"])
    for p in results:
        assert any(t in p.tags for t in ["security", "review"])


# ── Prompt retrieval ─────────────────────────────────────────────


def test_get_prompt(library_dir: Path):
    lib = PromptLibrary(library_dir)
    p = lib.get_prompt("code_review")
    assert p is not None
    assert "Code Review" in p.title


def test_get_prompt_not_found(library_dir: Path):
    lib = PromptLibrary(library_dir)
    p = lib.get_prompt("nonexistent_prompt")
    assert p is None


def test_code_review_has_variants(library_dir: Path):
    lib = PromptLibrary(library_dir)
    p = lib.get_prompt("code_review")
    assert p is not None
    assert len(p.variants) >= 3


# ── LLMVariant best_variant ──────────────────────────────────────


def test_best_variant_preferred(library_dir: Path):
    lib = PromptLibrary(library_dir)
    p = lib.get_prompt("code_review")
    v = p.best_variant("gpt")
    assert v is not None
    assert v.llm == "gpt"


def test_best_variant_fallback():
    p = Prompt(
        id="test", title="Test", category="dev", function="review",
        variants={"claude": LLMVariant(llm="claude", prompt="test claude")},
    )
    v = p.best_variant("gpt")
    assert v is not None
    assert v.llm == "claude"


def test_best_variant_none_when_no_variants():
    p = Prompt(id="empty", title="Empty", category="dev", function="general")
    v = p.best_variant("claude")
    assert v is None


def test_best_variant_honors_llm_order():
    p = Prompt(
        id="order", title="Order", category="dev", function="general",
        variants={
            "cerebras": LLMVariant(llm="cerebras", prompt="c"),
            "mistral": LLMVariant(llm="mistral", prompt="m"),
        },
    )
    v = p.best_variant("groq")  # groq not in variants, should fallback to first in LLM_CHOICES
    assert v is not None
    assert v.llm in p.variants


# ── Variable detection ───────────────────────────────────────────


def test_detect_variables():
    p = Prompt(
        id="test", title="Test", category="dev", function="general",
        variants={"claude": LLMVariant(llm="claude", prompt="Hello {{NAME}}, project {{PROJECT_NAME}}")},
    )
    vars_found = p.detect_variables("claude")
    assert "NAME" in vars_found
    assert "PROJECT_NAME" in vars_found


def test_detect_variables_returns_empty_when_none():
    p = Prompt(
        id="test", title="Test", category="dev", function="general",
        variants={"claude": LLMVariant(llm="claude", prompt="Hello world")},
    )
    assert p.detect_variables("claude") == []


def test_detect_variables_across_all_variants():
    p = Prompt(
        id="test", title="Test", category="dev", function="general",
        variants={
            "claude": LLMVariant(llm="claude", prompt="{{NAME}} from claude"),
            "gpt": LLMVariant(llm="gpt", prompt="{{NAME}} and {{VERSION}} from gpt"),
        },
    )
    vars_found = p.detect_variables()  # no llm_key -> all variants
    assert "NAME" in vars_found
    assert "VERSION" in vars_found


def test_inject_variables():
    p = Prompt(
        id="test", title="Test", category="dev", function="general",
        variants={"claude": LLMVariant(llm="claude", prompt="Hello {{NAME}}")},
    )
    v = p.best_variant("claude")
    text = v.prompt.replace("{{NAME}}", "World")
    assert text == "Hello World"


# ── Statistics ───────────────────────────────────────────────────


def test_stats(library_dir: Path):
    lib = PromptLibrary(library_dir)
    s = lib.stats()
    assert s["total_prompts"] > 0
    assert s["categories"] >= 5
    assert s["llms"] >= 1
    assert s["functions"] >= 1


def test_stats_consistency(library_dir: Path):
    lib = PromptLibrary(library_dir)
    s = lib.stats()
    assert s["total_prompts"] == lib.total_prompts
    assert s["categories"] == len(lib.categories)
    assert s["llms"] == len(lib.llms)
    assert s["functions"] == len(lib.functions)


# ── CRUD operations ──────────────────────────────────────────────


def test_create_and_delete_prompt(library_dir: Path):
    """Test creating a new prompt and deleting it in an isolated library."""
    lib = PromptLibrary(library_dir)
    data = {
        "id": "test_create_delete",
        "title": "Test Create Delete",
        "category": "dev",
        "function": "test",
        "description": "A test prompt for CRUD",
        "tags": ["test"],
        "variants": {
            "claude": {"llm": "claude", "prompt": "Test prompt content", "notes": "", "system_prompt": ""},
        },
    }
    p = lib.create_prompt(data)
    assert p is not None
    assert p.id == "test_create_delete"
    # Verify it was saved and reloaded
    lib2 = PromptLibrary(library_dir)
    p2 = lib2.get_prompt("test_create_delete")
    assert p2 is not None
    assert p2.title == "Test Create Delete"
    assert "claude" in p2.variants
    # Cleanup in isolated copy
    deleted = lib2.delete_prompt("test_create_delete")
    assert deleted
    lib3 = PromptLibrary(library_dir)
    assert lib3.get_prompt("test_create_delete") is None


def test_delete_nonexistent_prompt(library_dir: Path):
    lib = PromptLibrary(library_dir)
    assert not lib.delete_prompt("nonexistent_prompt_xyz")


def test_save_prompt_updates_content(library_dir: Path):
    lib = PromptLibrary(library_dir)
    p = lib.get_prompt("code_review")
    assert p is not None
    original_title = p.title
    p.title = "Updated Title For Testing"
    lib.save_prompt(p)
    # Reload to verify
    lib2 = PromptLibrary(library_dir)
    p2 = lib2.get_prompt("code_review")
    assert p2 is not None
    assert p2.title == "Updated Title For Testing"
    # Restore in isolated copy (not packaged assets)
    p2.title = original_title
    lib2.save_prompt(p2)


# ── Export / Import ──────────────────────────────────────────────


def test_export_prompts(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    prompts = lib.filter(category="dev", function="audit")
    assert len(prompts) >= 1
    count = lib.export_prompts(prompts, tmp_path / "export_txt", fmt="txt")
    assert count >= len(prompts)
    files = list((tmp_path / "export_txt").iterdir())
    assert len(files) >= len(prompts)
    for f in files:
        assert f.suffix == ".txt"
        text = f.read_text(encoding="utf-8")
        assert text.startswith("#")


def test_export_prompts_markdown(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    prompts = lib.filter(category="meta")
    if not prompts:
        return
    count = lib.export_prompts(prompts, tmp_path / "export_md", fmt="md")
    assert count >= len(prompts)
    for f in (tmp_path / "export_md").iterdir():
        assert f.suffix == ".md"


def test_export_empty_list(library_dir: Path, tmp_path: Path):
    lib = PromptLibrary(library_dir)
    count = lib.export_prompts([], tmp_path / "export_empty")
    assert count == 0


def test_import_markdown(library_dir: Path, tmp_path: Path):
    md_file = tmp_path / "test_prompt.md"
    md_file.write_text(
        "# Test Import Prompt\n"
        "## Prompt\n"
        "This is a test prompt.\n"
        "## Expected Result\n"
        "Works fine.\n",
        encoding="utf-8",
    )
    lib = PromptLibrary(library_dir)
    p = lib.import_markdown(md_file, category="dev")
    assert p is not None
    assert "Test Import Prompt" in p.title
    assert "claude" in p.variants
    assert "test prompt" in p.variants["claude"].prompt.lower()
    lib.delete_prompt(p.id)
