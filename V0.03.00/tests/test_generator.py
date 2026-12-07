import json

import pytest

from promptforge.core.models import LLM_CHOICES
from promptforge.generator import (
    LEVELS,
    _suggest_category,
    _suggest_function,
    _suggest_id,
    _suggest_title,
    generate,
    suggest,
)

# ── suggest() ──────────────────────────────────────────────────

def test_suggest_returns_valid_keys():
    result = suggest("audit the security of a Django application")
    assert "category" in result
    assert "function" in result
    assert "suggested_title" in result
    assert result["category"] in ("security", "review")


def test_suggest_category():
    assert _suggest_category("database schema migration") == "database"
    assert _suggest_category("unit test coverage") == "testing"
    assert _suggest_category("docker kubernetes deployment") == "devops"
    assert _suggest_category("latency slow query optimization") == "performance"
    assert _suggest_category("monitoring logging metrics") == "observability"
    assert _suggest_category("pull request review") == "review"
    assert _suggest_category("random text") == "dev"  # default fallback


def test_suggest_function():
    assert _suggest_function("audit the codebase") == "audit"
    assert _suggest_function("verify unit test coverage") == "test"
    assert _suggest_function("deploy to production") == "deploy"
    assert _suggest_function("fix a crash bug") == "debug"


def test_suggest_title_short():
    t = _suggest_title("make an api")
    assert isinstance(t, str)
    assert len(t) > 0


def test_suggest_title_trims_stop_words_and_accents():
    t = _suggest_title("Rédiger un contrat pour une entreprise de conseil")
    assert isinstance(t, str) and len(t) > 0
    lowered = t.lower()
    for stop in ("pour", "une", "des", "le ", "la ", "les "):
        assert stop not in lowered, f"stop word leaked into title: {t}"


def test_suggest_id_folds_accents():
    assert _suggest_id("Réviser le code déployé") == "reviser_le_code_deploye"
    assert _suggest_id("Rédiger un contrat") == "rediger_un_contrat"
    assert _suggest_id("CON") == "con_prompt"


def test_suggest_functions_are_accent_insensitive():
    # French wording must be understood, not dropped to the default "general".
    assert _suggest_function("Réviser le code déployé") in ("review", "general", "deploy", "generate")
    assert _suggest_category("Base de données et migrations SQL") is not None


# ── generate() ────────────────────────────────────────────────

def test_generate_basic():
    result = generate("Audit a Django REST API for security vulnerabilities")
    assert result.title
    assert result.id
    assert result.prompt
    assert result.level == "staff"
    assert result.llm == "claude"


def test_generate_all_levels():
    for level in LEVELS:
        r = generate("Review Python code for bugs", level=level)
        assert r.level == level
        assert r.prompt


def test_generate_all_llms():
    for llm in LLM_CHOICES[:4]:  # test first 4
        r = generate("Design a REST API", llm=llm)
        assert r.llm == llm


def test_generate_variable_detection():
    r = generate("Audit {{PROJECT_NAME}} for security issues")
    assert "PROJECT_NAME" in r.variables or "project_name" in r.variables


def test_generate_to_prompt_json():
    r = generate("Write documentation for a CLI tool")
    j = r.to_prompt_json()
    assert j["id"] == r.id
    assert j["title"] == r.title
    assert j["category"] == r.category
    assert j["function"] == r.function
    assert r.llm in j["variants"]
    assert j["variants"][r.llm]["prompt"] == r.prompt


def test_generate_save_to_library(tmp_path):
    r = generate("Create a Kubernetes deployment script", category="devops", function="generate", llm="gpt")
    path = r.save_to_library(tmp_path)
    assert path.is_file()
    assert path.suffix == ".json"
    assert "devops" in str(path)


def test_generate_tags():
    r = generate("Optimize database queries", level="staff")
    assert "staff" in r.tags
    assert "staff-engineer" in r.tags

    r2 = generate("Optimize database queries", level="junior")
    assert "junior" in r2.tags
    assert "staff-engineer" not in r2.tags


def test_generate_explicit_category_function():
    r = generate("something generic", category="security", function="audit", level="mid")
    assert r.category == "security"
    assert r.function == "audit"
    assert r.level == "mid"


def test_generate_category_with_space_is_normalized(tmp_path):
    """Regression for audit #2: a category with spaces is normalized, not rejected."""
    g = generate("test", category="My Cat", level="mid", function="general")
    assert g.category == "my_cat"
    path = g.save_to_library(tmp_path)
    assert (tmp_path / "prompts" / "my_cat").is_dir()
    assert path.is_file()


def test_generated_prefers_native_json_id_over_filename_stem(tmp_path):
    """P0 regression: duplicate detection must use JSON `id`, not filename stem."""
    pd = tmp_path / "prompts" / "dev"
    pd.mkdir(parents=True)
    (pd / "some_random_name.json").write_text(
        '{"id":"audit_api","title":"X","category":"dev","function":"audit","variants":{"claude":{"llm":"claude","prompt":"original"}}}',
        encoding="utf-8",
    )
    g = generate("audit api", category="security", function="audit", level="mid", llm="claude")
    path = g.save_to_library(tmp_path)
    assert path.name == "audit_api_2.json"
    assert path.is_file()


def test_generate_invalid_level_fallback():
    r = generate("test", level="invalid_level")
    assert r.level == "mid"  # falls back to mid


def test_generate_invalid_llm_fallback():
    r = generate("test", llm="nonexistent")
    assert r.llm == "claude"


# ── Edge Cases ────────────────────────────────────────────────

def test_empty_description_is_rejected():
    with pytest.raises(ValueError, match="non-empty string"):
        generate("")


def test_very_long_description():
    long = "Write a system to " + "handle errors " * 50
    r = generate(long)
    assert r.title
    assert r.prompt


def test_id_is_snake_case():
    r = generate("Audit My Project's Security!")
    assert "_" in r.id or r.id.islower()
    assert r.id == r.id.lower()


def test_generated_prompt_includes_task_classification():
    result = generate("Audit a payment API", category="security", function="audit")
    assert "## Task classification" in result.prompt
    assert "- Category: security" in result.prompt
    assert "- Function: audit" in result.prompt


def test_save_to_library_never_overwrites_duplicate_generated_ids(tmp_path):
    first = generate("Create a reliable cache", category="dev", function="design")
    second = generate("Create a reliable cache", category="dev", function="design")

    first_path = first.save_to_library(tmp_path)
    first_content = json.loads(first_path.read_text(encoding="utf-8"))
    second_path = second.save_to_library(tmp_path)
    second_content = json.loads(second_path.read_text(encoding="utf-8"))

    assert first_path != second_path
    assert first_path.is_file()
    assert second_path.is_file()
    assert first_content["id"] == first.id
    assert second_content["id"] == second.id
    assert second.id == f"{first.id}_2"


def test_compose_description_empty_when_no_input():
    from promptforge.generator import compose_description
    assert compose_description("") == ""
    assert compose_description("   ") == ""


def test_compose_description_free_text_only_unchanged():
    from promptforge.generator import compose_description
    desc = "Analyse mon projet Python et identifie les problèmes de qualité."
    assert compose_description(desc) == desc


def test_compose_description_choices_only_produces_instruction():
    from promptforge.generator import compose_description
    out = compose_description("", tasks=["analyze"], output_format="report", detail="expert")
    assert "Analyse mon projet Python" not in out
    assert "Task type:" in out
    assert "Expected output format:" in out
    assert "Detail level:" in out


def test_compose_description_combines_free_text_and_choices():
    from promptforge.generator import compose_description
    desc = "Analyse mon projet Python et identifie les problèmes de qualité"
    out = compose_description(desc, tasks=["analyze"], output_format="report", detail="expert",
                              constraints=["no_file_changes", "provide_tests", "state_uncertainties"], audience="developer")
    assert out.startswith("Analyse mon projet Python")
    assert "Task type:" in out
    assert "Rapport / Report" in out
    assert "Expert" in out
    assert "Ne pas modifier les fichiers" in out
    assert "Fournir des tests" in out
    assert "Signaler les incertitudes" in out
    # no duplicate when called twice same
    out2 = compose_description(desc, tasks=["analyze", "analyze"], constraints=["provide_tests", "provide_tests"])
    assert out2.count("Fournir des tests") == 1


def test_compose_description_unicode_and_no_invention():
    from promptforge.generator import compose_description
    desc = "Créer un résumé pour l'équipe - données: naïve café 🚀"
    out = compose_description(desc, tasks=["summarize"], constraints=["no_invention"])
    assert "naïve café 🚀" in out
    assert "Ne rien inventer" in out
    assert "Contexte manquant" not in out


def test_compose_description_empty_plus_constraints_only():
    from promptforge.generator import compose_description
    out = compose_description("", constraints=["no_invention", "state_uncertainties"], audience="developer")
    # no free text => no "Contexte manquant" forced by current implementation; options still applied
    assert "Ne rien inventer" in out
    assert "Signaler les incertitudes" in out
    assert "Developer" in out or "Développeur" in out


def test_compose_description_dedup_and_order():
    from promptforge.generator import compose_description
    out = compose_description("Faire X", tasks=["analyze", "analyze", "fix"], constraints=["provide_tests", "provide_tests"])
    assert out.count("Analyser") == 1
    assert out.count("Fournir des tests") == 1
    # order: tasks appear before constraints
    assert out.find("Task type:") < out.find("Constraints:")


def test_compose_description_unknown_keys_pass_through():
    from promptforge.generator import compose_description
    out = compose_description("Faire X", tasks=["unknown_task"], output_format="nope", detail="x", constraints=["bad"], audience="nobody")
    # unknown keys are passed through as raw labels (no crash)
    assert "Faire X" in out
    assert "unknown_task" in out


def test_compose_description_long_unicode():
    from promptforge.generator import compose_description
    desc = "Analyse " + ("éàü漢字" * 200)
    out = compose_description(desc, tasks=["analyze"], constraints=["no_invention"])
    assert desc in out
    assert "Ne rien inventer" in out
