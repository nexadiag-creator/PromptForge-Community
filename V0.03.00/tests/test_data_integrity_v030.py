"""v0.3.0 data-integrity regression tests (non-silent loss)."""
from __future__ import annotations

import json
import os

import pytest

from promptforge import PromptLibrary
from promptforge.core.library import PromptValidationError, _slugify, _validate_slug
from promptforge.core.models import LLMVariant, Prompt
from promptforge.core.native_json import native_to_prompt, prompt_to_native
from promptforge.generator import generate


def _p(pid="x", cat="dev", title="T", body="Body", llm="claude"):
    return Prompt(
        id=pid,
        title=title,
        category=cat,
        function="general",
        description="d",
        context="c",
        source="s",
        tags=["t"],
        expected_result="e",
        variables=[],
        variants={llm: LLMVariant(llm=llm, prompt=body, notes="n", system_prompt="sys")},
    )


def _lib(tmp_path, name="lib"):
    return PromptLibrary(user_library_dir=tmp_path / name)


def test_windows_reserved_names_rejected():
    names = ["CON", "PRN", "AUX", "NUL", "con", "Nul", "COM1", "COM9", "com5", "LPT1", "LPT9", "lpt3", "CON.txt", "COM1.md", "NUL.", "LPT9.txt"]
    for name in names:
        with pytest.raises(PromptValidationError):
            _validate_slug(name, field="id")
    _validate_slug("conf", field="id")
    _validate_slug("com", field="id")


def test_save_prompt_no_silent_overwrite(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("a", body="orig"))
    target = next((tmp_path / "lib" / "prompts").rglob("a.json"))
    before = target.read_bytes()
    with pytest.raises(PromptValidationError):
        lib.save_prompt(_p("a", body="changed"))
    assert target.read_bytes() == before
    assert lib.get_prompt("a").variants["claude"].prompt == "orig"


def test_save_prompt_json_no_silent_overwrite(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt_json(_p("a", body="orig"), tmp_path / "lib" / "prompts")
    target = tmp_path / "lib" / "prompts" / "dev" / "a.json"
    before = target.read_bytes()
    with pytest.raises(PromptValidationError):
        lib.save_prompt_json(_p("a", body="changed"), tmp_path / "lib" / "prompts")
    assert target.read_bytes() == before


def test_create_prompt_no_silent_overwrite(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("a", body="orig"))
    target = next((tmp_path / "lib" / "prompts").rglob("a.json"))
    before = target.read_bytes()
    with pytest.raises(PromptValidationError):
        lib.create_prompt({"id": "a", "category": "dev", "title": "X", "function": "general", "variants": {"claude": {"llm": "claude", "prompt": "x"}}})
    assert target.read_bytes() == before


def test_replace_prompt_rename_collision_refused_and_original_intact(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("a", body="A"))
    lib.save_prompt(_p("b", body="B"))
    a = lib.get_prompt("a")
    bfile = next((tmp_path / "lib" / "prompts").rglob("b.json"))
    before_b = bfile.read_bytes()
    renamed = _p("b", body="A-changed")
    renamed.title = "A"
    with pytest.raises(PromptValidationError):
        lib.replace_prompt(a, renamed)
    assert bfile.read_bytes() == before_b
    assert lib.get_prompt("a").variants["claude"].prompt == "A"
    assert lib.get_prompt("b").variants["claude"].prompt == "B"


def test_replace_prompt_safe_rename_and_backup(tmp_path, monkeypatch):
    lib = _lib(tmp_path)
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib.save_prompt(_p("a", body="A"))
    old = lib.get_prompt("a")
    renamed = _p("a2", body="A2")
    renamed.title = "A2"
    lib.replace_prompt(old, renamed)
    assert lib.get_prompt("a") is None
    assert lib.get_prompt("a2").variants["claude"].prompt == "A2"
    assert any((tmp_path / "backups").rglob("a.json"))


def test_delete_prompt_ambiguous_duplicate_refused(tmp_path):
    libroot = tmp_path / "lib"
    d1 = libroot / "prompts" / "dev" / "x.json"
    d2 = libroot / "prompts" / "gen" / "x.json"
    d1.parent.mkdir(parents=True)
    d2.parent.mkdir(parents=True)
    d1.write_text(json.dumps(vars(_p("x", "dev")) | {"variants": {"claude": {"llm": "claude", "prompt": "a", "notes": "", "system_prompt": ""}}}), encoding="utf-8")
    d2.write_text(json.dumps(vars(_p("x", "gen")) | {"variants": {"claude": {"llm": "claude", "prompt": "b", "notes": "", "system_prompt": ""}}}), encoding="utf-8")
    lib2 = PromptLibrary(library_dir=libroot)
    with pytest.raises(PromptValidationError):
        lib2.delete_prompt("x")
    assert d1.exists() and d2.exists()


def test_import_markdown_collision_and_invalid_utf8(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("m", cat="dev", body="orig"))
    md = tmp_path / "m.md"
    md.write_text("# X\n\n## Prompt\n\nchanged\n", encoding="utf-8")
    target = next((tmp_path / "lib" / "prompts").rglob("m.json"))
    before = target.read_bytes()
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(md, category="dev")
    assert target.read_bytes() == before
    bad = tmp_path / "bad.md"
    bad.write_bytes(b"\xff\xfe# T\n## Prompt\nx")
    with pytest.raises(PromptValidationError, match="UTF-8"):
        lib.import_markdown(bad, category="dev")


def test_import_markdown_many_no_partial_on_prevalidation(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("existing", cat="dev", body="orig"))
    a = tmp_path / "a.md"
    a.write_text("# A\n\n## Prompt\n\nA\n", encoding="utf-8")
    bad = tmp_path / "bad.md"
    bad.write_bytes(b"\xff\xfe")
    before = sorted(str(p) for p in (tmp_path / "lib" / "prompts").rglob("*.json"))
    with pytest.raises(PromptValidationError):
        lib.import_markdown_many([a, bad], category="dev")
    after = sorted(str(p) for p in (tmp_path / "lib" / "prompts").rglob("*.json"))
    assert before == after
    assert lib.get_prompt("a") is None


def test_save_refuses_oversized_prompt_before_write(tmp_path):
    """Save-side size guard must match the load-side 2 MiB limit (no silent drop)."""
    lib = _lib(tmp_path)
    big = _p("big", body="x" * (2 * 1024 * 1024))
    with pytest.raises(PromptValidationError, match="File too large"):
        lib.save_prompt(big)
    assert lib.get_prompt("big") is None


def test_export_import_markdown_roundtrip_preserves_fields(tmp_path):
    """Export -> import must keep title/description/notes/system/expected in their own fields."""
    lib = _lib(tmp_path)
    src = _p("revue_code", cat="dev", title="Revue de code")
    src.description = "Description café"
    src.context = "Contexte"
    src.source = "src"
    src.tags = ["code"]
    src.expected_result = "Résultat attendu"
    src.variables = ["PROJET"]
    src.variants["claude"].notes = "les notes"
    src.variants["claude"].system_prompt = "le system"
    src.variants["claude"].prompt = "Body {{PROJET}}"
    out = tmp_path / "out"
    out.mkdir()
    assert lib.export_prompts([src], out, "md") == 1
    text = (out / f"{src.id}_claude.md").read_text(encoding="utf-8")
    assert "# Revue de code" in text
    assert "> Description café" in text
    assert "**System Prompt:**" in text
    assert "**Notes:**" in text
    assert "## Expected Result" in text
    reloaded = lib.import_markdown(out / f"{src.id}_claude.md", "dev")
    assert reloaded.title == "Revue de code"
    assert reloaded.description == "Description café"
    assert reloaded.expected_result == "Résultat attendu"
    assert reloaded.variants["claude"].system_prompt == "le system"
    assert reloaded.variants["claude"].notes == "les notes"
    assert reloaded.variants["claude"].prompt == "Body {{PROJET}}"
    assert reloaded.variables == ["PROJET"]


def test_slugify_folds_accents_and_rejects_unsafe(tmp_path):
    assert _slugify("Développement", field="category", fold_spaces=False) == "developpement"
    assert _slugify("Rédiger un contrat", field="id") == "rediger_un_contrat"
    assert _slugify("Réviser le code déployé", field="id") == "reviser_le_code_deploye"
    with pytest.raises(PromptValidationError):
        _slugify("../../evil", field="category", fold_spaces=False)
    with pytest.raises(PromptValidationError):
        _slugify("bad cat", field="category", fold_spaces=False)


def test_french_user_scenario_accented_category_roundtrip_and_search(tmp_path, monkeypatch):
    """Qualification scenario: French user — accents, export/import, oversized prompt."""
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    gen = generate("Rédiger un contrat pour une entreprise avec des tests unitaires")
    gen.save_to_library(lib.library_dir)
    reloaded = PromptLibrary()
    assert reloaded.get_prompt(gen.id) is not None
    # Accent-insensitive search finds the French content.
    found = reloaded.filter(search="rédiger un contrat")
    assert found, "accent-insensitive search failed"
    # Export -> import roundtrip keeps the generated fields.
    out = tmp_path / "out"
    out.mkdir()
    assert reloaded.export_native_json([reloaded.get_prompt(gen.id)], out, single_file=tmp_path / "b.json") == 1
    dst = PromptLibrary(user_library_dir=tmp_path / "dst")
    dst.import_native_json_bundle(tmp_path / "b.json")
    assert dst.get_prompt(gen.id) is not None


def test_export_prompts_no_overwrite_and_tmp(tmp_path):
    lib = _lib(tmp_path)
    p = _p("x")
    out = tmp_path / "out"
    out.mkdir()
    target = out / "x_claude.md"
    target.write_text("PREEXISTING", encoding="utf-8")
    with pytest.raises(PromptValidationError):
        lib.export_prompts([p], out, "md")
    assert target.read_text(encoding="utf-8") == "PREEXISTING"
    assert list(out.rglob("*.tmp")) == []


def test_native_json_lossless_roundtrip_and_strict(tmp_path):
    p = _p("x", cat="dev", title="Cafétéria 💡 '\"&<>", body="Cafétéria 💡 '\"&<>")
    favs = {"x"}
    native = prompt_to_native(p, favorites=favs)
    p2, favs2 = native_to_prompt(native)
    assert p2 == p
    assert favs2 == favs
    with pytest.raises(PromptValidationError):
        native_to_prompt({"schema_version": 999, "kind": "promptforge-native-json", "prompt": {}, "favorites": []})
    with pytest.raises(PromptValidationError):
        native_to_prompt({"schema_version": 1, "kind": "promptforge-native-json", "prompt": {"id": "x", "title": "t", "category": "dev", "function": "g", "variants": {}}, "favorites": []})
    lib = _lib(tmp_path, "src")
    lib.save_prompt(p)
    out = tmp_path / "nat"
    lib.export_native_json([p], out, favorites=favs)
    lib2 = _lib(tmp_path, "dst")
    p3, favs3 = lib2.import_native_json(out / "x.json")
    assert p3 == p
    assert favs3 == favs


def test_backup_library_and_restore(tmp_path, monkeypatch):
    lib = _lib(tmp_path)
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib.save_prompt(_p("x", body="orig"))
    b = lib.backup_library(label="test")
    assert (b / "manifest.json").is_file()
    assert any((b / "prompts").rglob("x.json"))
    target = tmp_path / "restored"
    lib.restore_library(b, restore_into=target)
    assert (target / "dev" / "x.json").is_file() or list(target.rglob("x.json"))
    with pytest.raises(PromptValidationError):
        lib.restore_library(b, restore_into=target)


def test_corrupt_json_load_error_not_silent(tmp_path):
    lib = _lib(tmp_path)
    d = tmp_path / "lib" / "prompts" / "dev"
    d.mkdir(parents=True)
    (d / "bad.json").write_text("{ not json", encoding="utf-8")
    lib.reload()
    assert lib.get_load_errors()


def test_load_prompt_json_strict_types(tmp_path):
    lib = _lib(tmp_path)
    d = tmp_path / "lib" / "prompts" / "dev"
    d.mkdir(parents=True)
    (d / "x.json").write_text(json.dumps({"id": "x", "title": 123, "category": "dev", "function": "g", "variants": {"claude": {"llm": "claude", "prompt": "x"}}}), encoding="utf-8")
    lib.reload()
    assert lib.get_prompt("x") is None
    assert lib.get_load_errors()


def test_badge_escapes_html():
    if not os.environ.get("CI"):
        pytest.importorskip("PySide6")
    else:
        import importlib.util
        if importlib.util.find_spec("PySide6") is None:
            raise AssertionError("PySide6 is required in CI for GUI safety tests")
    from promptforge._gui_app import _badge
    s = _badge("<img src=x onerror=1>&'\"", "#fff")
    assert "<img" not in s
    assert "&lt;" in s
    assert "&amp;" in s


def test_migrate_markdown_uses_prompts_dir_no_overwrite(tmp_path):
    md = tmp_path / "md"
    md.mkdir()
    (md / "a.md").write_text("# A\n\n## Prompt\n\nA\n", encoding="utf-8")
    out = tmp_path / "out"
    res = PromptLibrary.migrate_markdown(md, out)
    assert res
    assert list(out.rglob("*.json"))
    with pytest.raises(PromptValidationError):
        PromptLibrary.migrate_markdown(md, out)


def test_save_to_library_no_silent_overwrite(tmp_path):
    libdir = tmp_path / "library"
    libdir.mkdir()
    from promptforge.generator import generate
    gen = generate("test description", level="staff", category="dev", function="plan", llm="claude")
    gen.id = "x"
    gen.category = "dev"
    out1 = gen.save_to_library(libdir)
    first = out1.read_text(encoding="utf-8")
    out2 = gen.save_to_library(libdir)
    assert out1 != out2
    assert out1.read_text(encoding="utf-8") == first


def _bundle(prompts, favorites=("x",)):
    return {
        "schema_version": 1,
        "kind": "promptforge-native-json-bundle",
        "prompts": [prompt_to_native(p, favorites=favorites) for p in prompts],
        "favorites": sorted(favorites),
    }


def test_native_bundle_export_import_roundtrip(tmp_path):
    lib = _lib(tmp_path, "src")
    p1, p2 = _p("a", "dev"), _p("b", "gen")
    lib.save_prompt(p1)
    lib.save_prompt(p2)
    bundle = tmp_path / "bundle.json"
    lib.export_native_json([p1, p2], tmp_path / "ignored", favorites={"a"}, single_file=bundle)
    dst = _lib(tmp_path, "dst")
    prompts, favs = dst.import_native_json_bundle(bundle)
    assert {p.id for p in prompts} == {"a", "b"}
    assert favs == {"a"}
    assert dst.get_prompt("a") is not None and dst.get_prompt("b") is not None


def test_native_bundle_collision_writes_nothing(tmp_path):
    lib = _lib(tmp_path, "src")
    p1, p2 = _p("a", "dev"), _p("b", "gen")
    lib.save_prompt(p1)
    lib.save_prompt(p2)
    bundle = tmp_path / "bundle.json"
    bundle.write_text(json.dumps(_bundle([p1, p2])), encoding="utf-8")
    dst = _lib(tmp_path, "dst")
    dst.save_prompt(_p("b", "gen", body="existing"))
    before = sorted(str(p) for p in (tmp_path / "dst" / "prompts").rglob("*.json"))
    with pytest.raises(PromptValidationError, match="collision"):
        dst.import_native_json_bundle(bundle)
    after = sorted(str(p) for p in (tmp_path / "dst" / "prompts").rglob("*.json"))
    assert before == after
    assert dst.get_prompt("a") is None


def test_native_bundle_duplicate_id_refused(tmp_path):
    dup = _p("dup", "dev")
    bundle = tmp_path / "bundle.json"
    bundle.write_text(json.dumps(_bundle([dup, dup])), encoding="utf-8")
    lib = _lib(tmp_path)
    with pytest.raises(PromptValidationError, match="duplicate"):
        lib.import_native_json_bundle(bundle)
    assert lib.get_prompt("dup") is None


def test_native_bundle_invalid_utf8(tmp_path):
    bundle = tmp_path / "bundle.json"
    bundle.write_bytes(b"\xff\xfe{not json")
    lib = _lib(tmp_path)
    with pytest.raises(PromptValidationError, match="UTF-8"):
        lib.import_native_json_bundle(bundle)


def test_cli_json_import_bundle(tmp_path, monkeypatch):
    import sys

    from promptforge import cli

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    src = _lib(tmp_path, "src")
    p = _p("cli", "dev")
    src.save_prompt(p)
    bundle = tmp_path / "bundle.json"
    src.export_native_json([p], tmp_path / "ignored", single_file=bundle)
    monkeypatch.setattr(sys, "argv", ["promptforge", "json-import", str(bundle)])
    cli.main()
    dst = PromptLibrary()
    assert dst.get_prompt("cli") is not None


def test_save_prompt_cross_category_duplicate_refused(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("x", "dev"))
    with pytest.raises(PromptValidationError, match="cross-category"):
        lib.save_prompt(_p("x", "gen"))
    assert (tmp_path / "lib" / "prompts" / "dev" / "x.json").is_file()
    assert not (tmp_path / "lib" / "prompts" / "gen" / "x.json").exists()


def _write_prompt_file(root, cat, prompt):
    d = root / "prompts" / cat
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{prompt.id}.json").write_text(
        json.dumps({
            "id": prompt.id,
            "title": prompt.title,
            "category": cat,
            "function": prompt.function,
            "description": prompt.description,
            "context": prompt.context,
            "source": prompt.source,
            "tags": prompt.tags,
            "expected_result": prompt.expected_result,
            "variables": prompt.variables,
            "variants": {
                k: {"llm": v.llm, "prompt": v.prompt, "notes": v.notes, "system_prompt": v.system_prompt}
                for k, v in prompt.variants.items()
            },
        }),
        encoding="utf-8",
    )


def test_delete_prompt_explicit_category_duplicate(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    libroot = tmp_path / "lib"
    _write_prompt_file(libroot, "aaa", _p("dup", "aaa", body="aaa"))
    _write_prompt_file(libroot, "zzz", _p("dup", "zzz", body="zzz"))
    lib = PromptLibrary(library_dir=libroot)
    # duplicate id within the same writable dir is reported, not silent
    assert any("duplicate" in e.lower() for e in lib.get_load_errors())
    assert lib.delete_prompt("dup", category="aaa") is True
    assert not (libroot / "prompts" / "aaa" / "dup.json").exists()
    assert (libroot / "prompts" / "zzz" / "dup.json").is_file()
    assert lib.get_prompt("dup").category == "zzz"


def test_delete_user_override_reveals_bundled_without_false_error(tmp_path):
    bundled = tmp_path / "bundled"
    _write_prompt_file(bundled, "dev", _p("same", "dev", title="Bundled", body="bundled"))
    user = tmp_path / "user"
    _write_prompt_file(user, "dev", _p("same", "dev", title="Override", body="override"))
    lib = PromptLibrary(user_library_dir=user)
    lib.bundled_library_dir = bundled
    lib.reload()
    assert lib.get_prompt("same").title == "Override"
    # Deleting the writable override must succeed and reveal the bundled prompt.
    assert lib.delete_prompt("same") is True
    assert lib.get_prompt("same").title == "Bundled"
    assert (bundled / "prompts" / "dev" / "same.json").is_file()


def test_markdown_loader_normalizes_and_rejects_reserved(tmp_path):
    lib = _lib(tmp_path)
    d = tmp_path / "lib" / "prompts" / "dev"
    d.mkdir(parents=True)
    (d / "Good_Name.md").write_text("# G\n\n## Prompt\nbody\n", encoding="utf-8")
    # On Windows a reserved device name such as `con.md` cannot be created as
    # an ordinary file (the write is diverted). Only assert the explicit load
    # error where the filesystem actually allows creating the file.
    reserved = d / "con.md"
    try:
        reserved.write_text("# C\n\n## Prompt\nbody\n", encoding="utf-8")
    except OSError:
        pass
    reserved_created = reserved.is_file()
    lib.reload()
    assert lib.get_prompt("good_name") is not None
    assert lib.get_prompt("con") is None
    if reserved_created:
        assert any("con.md" in e for e in lib.get_load_errors())


def test_variant_key_uppercase_normalized_on_load_with_warning(tmp_path, caplog):
    lib = _lib(tmp_path)
    d = tmp_path / "lib" / "prompts" / "dev"
    d.mkdir(parents=True)
    src = d / "x.json"
    src.write_text(json.dumps({
        "id": "x", "title": "X", "category": "dev", "function": "general",
        "variants": {"Claude": {"llm": "Claude", "prompt": "x"}},
    }), encoding="utf-8")
    with caplog.at_level("WARNING"):
        lib.reload()
    p = lib.get_prompt("x")
    assert p is not None
    assert set(p.variants.keys()) == {"claude"}
    assert p.variants["claude"].llm == "claude"
    # Original file preserved (no silent migration/write).
    raw = json.loads(src.read_text(encoding="utf-8"))
    assert list(raw["variants"].keys()) == ["Claude"]
    assert not lib.get_load_errors()
    assert "normalized legacy variant key" in caplog.text
    assert "source file unchanged" in caplog.text


def test_variant_key_case_collision_after_normalization_rejected(tmp_path):
    lib = _lib(tmp_path)
    d = tmp_path / "lib" / "prompts" / "dev"
    d.mkdir(parents=True)
    (d / "x.json").write_text(json.dumps({
        "id": "x", "title": "X", "category": "dev", "function": "general",
        "variants": {
            "Claude": {"llm": "claude", "prompt": "x"},
            "claude": {"llm": "claude", "prompt": "y"},
        },
    }), encoding="utf-8")
    lib.reload()
    assert lib.get_prompt("x") is None
    errs = "\n".join(lib.get_load_errors())
    assert "collision after normalization" in errs


def test_export_prevalidation_no_partial(tmp_path):
    lib = _lib(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    (out / "b_claude.md").write_text("X", encoding="utf-8")
    with pytest.raises(PromptValidationError):
        lib.export_prompts([_p("a"), _p("b")], out, "md")
    assert not (out / "a_claude.md").exists()
    assert (out / "b_claude.md").read_text(encoding="utf-8") == "X"


def test_replace_prompt_category_move(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib(tmp_path)
    lib.save_prompt(_p("x", "dev"))
    old = lib.get_prompt("x")
    moved = _p("x", "gen")
    lib.replace_prompt(old, moved)
    assert not (tmp_path / "lib" / "prompts" / "dev" / "x.json").exists()
    assert (tmp_path / "lib" / "prompts" / "gen" / "x.json").is_file()
    assert lib.get_prompt("x").category == "gen"


def test_generator_avoids_windows_reserved_id():
    from promptforge.generator import _suggest_id
    assert _suggest_id("CON") == "con_prompt"
    _validate_slug(_suggest_id("CON"), field="id")


def test_atomic_write_no_temp_or_lock_residue(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("x"))
    files = list((tmp_path / "lib" / "prompts").rglob("*"))
    assert not [f for f in files if f.name.endswith(".tmp") or f.name.endswith(".lock")]


def test_title_non_string_is_load_error_not_crash(tmp_path):
    lib = _lib(tmp_path)
    d = tmp_path / "lib" / "prompts" / "dev"
    d.mkdir(parents=True)
    (d / "bad.json").write_text(json.dumps({
        "id": "bad", "title": 123, "category": "dev", "function": "general",
        "variants": {"claude": {"llm": "claude", "prompt": "x"}},
    }), encoding="utf-8")
    lib.reload()
    assert lib.get_prompt("bad") is None
    assert any("title" in e for e in lib.get_load_errors())
    # filtering/searching must not raise on a rejected file
    assert lib.filter(search="anything") == []


def test_save_prompt_rejects_reserved_id(tmp_path):
    lib = _lib(tmp_path)
    for bad in ("con", "nul", "com1", "lpt9"):
        with pytest.raises(PromptValidationError, match="reserved"):
            lib.save_prompt(_p(bad))
    # Uppercase variants are rejected too (by the slug rule in that case).
    for bad in ("NUL", "COM1"):
        with pytest.raises(PromptValidationError):
            lib.save_prompt(_p(bad))


def test_import_markdown_collision_preserves_original(tmp_path):
    lib = _lib(tmp_path)
    lib.save_prompt(_p("notes", body="MY CAREFUL PROMPT"))
    md = tmp_path / "notes.md"
    md.write_text("# Notes\n\n## Prompt\nUNRELATED TEXT\n", encoding="utf-8")
    with pytest.raises(PromptValidationError, match="collision"):
        lib.import_markdown(md)
    assert lib.get_prompt("notes").variants["claude"].prompt == "MY CAREFUL PROMPT"
    target = next((tmp_path / "lib" / "prompts").rglob("notes.json"))
    assert "MY CAREFUL PROMPT" in target.read_text(encoding="utf-8")


def test_cli_import_markdown_collision_preserves_original(tmp_path, monkeypatch):
    """Reproduces the reported data-loss path: `promptforge import notes.md`."""
    import sys

    from promptforge import cli

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    lib.save_prompt(_p("notes", body="MY CAREFUL PROMPT"))
    md = tmp_path / "notes.md"
    md.write_text("# Notes\n\n## Prompt\nUNRELATED TEXT\n", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["promptforge", "import", str(md)])
    with pytest.raises(SystemExit) as excinfo:
        cli.main()
    assert excinfo.value.code == 1
    reloaded = PromptLibrary()
    assert reloaded.get_prompt("notes").variants["claude"].prompt == "MY CAREFUL PROMPT"


def _lib_data(tmp_path, name="a"):
    """Library whose favorites/backups live under tmp/<name> (fully isolated)."""
    return PromptLibrary(user_library_dir=tmp_path / name / "library")


def test_favorites_export_import_roundtrip(tmp_path):
    src = _lib_data(tmp_path, "src")
    src.save_prompt(_p("x"))
    src.save_favorites({"x"})
    bundle = tmp_path / "bundle.json"
    src.export_native_json(
        [_p("x")], tmp_path / "ignored", favorites=src.load_favorites(), single_file=bundle
    )
    dst = _lib_data(tmp_path, "dst")
    dst.import_native_json_bundle(bundle)
    assert dst.get_prompt("x") is not None
    assert dst.load_favorites() == {"x"}


def test_favorites_merge_on_import_never_drops_existing(tmp_path):
    dst = _lib_data(tmp_path, "dst")
    dst.save_favorites({"keep"})
    src = _lib_data(tmp_path, "src")
    bundle = tmp_path / "bundle.json"
    src.export_native_json([_p("x")], tmp_path / "ignored", favorites={"x"}, single_file=bundle)
    dst.import_native_json_bundle(bundle)
    assert dst.load_favorites() == {"keep", "x"}


def test_corrupt_favorites_blocks_native_import(tmp_path):
    dst = _lib_data(tmp_path, "dst")
    (tmp_path / "dst").mkdir(parents=True, exist_ok=True)
    (tmp_path / "dst" / "favorites.json").write_text("{ not json", encoding="utf-8")
    src = _lib_data(tmp_path, "src")
    bundle = tmp_path / "bundle.json"
    src.export_native_json([_p("x")], tmp_path / "ignored", favorites={"x"}, single_file=bundle)
    with pytest.raises(PromptValidationError, match="favorites"):
        dst.import_native_json_bundle(bundle)
    assert dst.get_prompt("x") is None


def test_backup_includes_favorites_and_restore(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    lib.save_favorites({"x"})
    b = lib.backup_library(label="fav")
    assert (b / "favorites.json").is_file()
    assert (b / "favorites.sha256").is_file()
    target = tmp_path / "restored"
    lib.restore_library(b, restore_into=target)
    assert (target / "favorites.json").is_file()
    assert json.loads((target / "favorites.json").read_text(encoding="utf-8")) == ["x"]


def test_cli_json_export_includes_favorites(tmp_path, monkeypatch):
    import sys

    from promptforge import cli

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    lib.save_prompt(_p("cli"))
    lib.save_favorites({"cli"})
    bundle = tmp_path / "bundle.json"
    monkeypatch.setattr(
        sys, "argv",
        ["promptforge", "json-export", str(tmp_path / "out"), "--file", str(bundle)],
    )
    cli.main()
    payload = json.loads(bundle.read_text(encoding="utf-8"))
    assert payload["favorites"] == ["cli"]


def test_backup_manifest_tampering_is_detected(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    b = lib.backup_library(label="tamper")
    # Tamper with a backed-up prompt after the manifest was written.
    target = next((b / "prompts").rglob("x.json"))
    target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(PromptValidationError, match="integrity check failed"):
        lib.restore_library(b, restore_into=tmp_path / "restore")


def test_backup_favorites_hash_tampering_is_detected(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    lib.save_favorites({"x"})
    b = lib.backup_library(label="favtamper")
    (b / "favorites.json").write_text('["tampered"]', encoding="utf-8")
    with pytest.raises(PromptValidationError, match="favorites integrity"):
        lib.restore_library(b, restore_into=tmp_path / "restore")


def test_restore_refuses_existing_target(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    b = lib.backup_library(label="t")
    target = tmp_path / "existing"
    target.mkdir()
    (target / "keep.txt").write_text("live", encoding="utf-8")
    with pytest.raises(PromptValidationError, match="already exists"):
        lib.restore_library(b, restore_into=target)
    assert (target / "keep.txt").read_text(encoding="utf-8") == "live"


def test_cli_backup_and_restore_roundtrip(tmp_path, monkeypatch):
    import sys

    from promptforge import cli

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = PromptLibrary()
    lib.save_prompt(_p("cli"))
    monkeypatch.setattr(sys, "argv", ["promptforge", "backup", "--label", "smoke"])
    cli.main()
    backups = sorted((tmp_path / "backups").glob("smoke*"))
    assert backups, "CLI backup should create a backup directory"
    monkeypatch.setattr(
        sys, "argv",
        ["promptforge", "restore", str(backups[0]), "--into", str(tmp_path / "restored")],
    )
    cli.main()
    assert (tmp_path / "restored" / "dev" / "cli.json").is_file()


def test_cli_validate_reports_corrupt_file(tmp_path, monkeypatch):
    import sys

    from promptforge import cli

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    d = tmp_path / "data" / "library" / "prompts" / "dev"
    d.mkdir(parents=True)
    (d / "bad.json").write_text(json.dumps({"id": "bad", "title": 123}), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["promptforge", "validate"])
    with pytest.raises(SystemExit) as excinfo:
        cli.main()
    assert excinfo.value.code == 1


def test_write_lock_blocks_concurrent_writer_and_releases(tmp_path):
    from promptforge.core.integrity import write_lock

    target = tmp_path / "x.json"
    with write_lock(target):
        with pytest.raises(PromptValidationError, match="could not acquire"):
            with write_lock(target, timeout=0.1):
                pass
    # Released: a new writer can acquire it.
    with write_lock(target, timeout=0.1):
        pass
    assert not (tmp_path / ".x.json.lock").exists()


def test_cli_export_no_overwrite_then_explicit_overwrite(tmp_path, monkeypatch):
    import sys

    from promptforge import cli

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    lib.save_prompt(_p("clix", body="BODY"))
    out = tmp_path / "out"
    target = out / "clix_claude.md"
    monkeypatch.setattr(sys, "argv", ["promptforge", "export", str(out)])
    cli.main()
    assert target.is_file()
    first = target.read_text(encoding="utf-8")
    assert "BODY" in first
    # Second export without --overwrite must fail and preserve the file.
    target.write_text("PRECIOUS", encoding="utf-8")
    with pytest.raises(SystemExit) as excinfo:
        cli.main()
    assert excinfo.value.code == 1
    assert target.read_text(encoding="utf-8") == "PRECIOUS"
    # Explicit --overwrite replaces it.
    monkeypatch.setattr(sys, "argv", ["promptforge", "export", str(out), "--overwrite"])
    cli.main()
    assert target.read_text(encoding="utf-8") == first


def test_cli_json_export_no_overwrite_then_explicit(tmp_path, monkeypatch):
    import sys

    from promptforge import cli

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    lib.save_prompt(_p("clij"))
    bundle = tmp_path / "bundle.json"
    monkeypatch.setattr(
        sys, "argv", ["promptforge", "json-export", str(tmp_path / "out"), "--file", str(bundle)]
    )
    cli.main()
    assert bundle.is_file()
    bundle.write_text("PRECIOUS", encoding="utf-8")
    with pytest.raises(SystemExit) as excinfo:
        cli.main()
    assert excinfo.value.code == 1
    assert bundle.read_text(encoding="utf-8") == "PRECIOUS"
    monkeypatch.setattr(
        sys, "argv",
        ["promptforge", "json-export", str(tmp_path / "out"), "--file", str(bundle), "--overwrite"],
    )
    cli.main()
    assert json.loads(bundle.read_text(encoding="utf-8"))["kind"] == "promptforge-native-json-bundle"


def test_import_markdown_accented_filename_id_is_folded(tmp_path):
    """Regression for audit #1: accented filename id must be folded, not `d_veloppement`."""
    lib = _lib(tmp_path)
    md = tmp_path / "Développement.md"
    md.write_text("# X\n\n## Prompt\n\nbody\n", encoding="utf-8")
    p = lib.import_markdown(md, category="dev")
    assert p.id == "developpement"
    assert lib.get_prompt("developpement") is not None
    # And no `d_veloppement` variant was created.
    assert lib.get_prompt("d_veloppement") is None


def test_render_prompt_markdown_shared_individual_equals_batch(tmp_path):
    """P0: individual and batch export use the SAME shared rendering."""
    from promptforge.core.library import render_prompt_markdown
    lib = _lib(tmp_path)
    src = _p("revue_code", cat="dev", title="Revue de code")
    src.description = "Démo accents éèà"
    src.context = "Contexte"
    src.source = "orig"
    src.tags = ["code"]
    src.expected_result = "Résultat"
    src.variants["claude"].notes = "les notes"
    src.variants["claude"].system_prompt = "le system"
    src.variants["claude"].prompt = "Body {{PROJET}}"
    v = src.variants["claude"]
    individual = render_prompt_markdown(src, v)
    # batch rendering for the single variant
    out = tmp_path / "out"
    out.mkdir()
    lib.export_prompts([src], out, "md")
    batch = (out / f"{src.id}_claude.md").read_text(encoding="utf-8")
    assert individual == batch
    # title not polluted with (llm)
    assert "# Revue de code (claude)" not in individual
    assert individual.startswith("# Revue de code\n")
    assert "**System Prompt:**" in individual and "le system" in individual
    assert "**Notes:**" in individual and "les notes" in individual
    assert "**Category:** dev" in individual


def test_roundtrip_individual_export_preserves_fields(tmp_path):
    """Original → render → import → compare field-by-field."""
    lib = _lib(tmp_path)
    src = _p("revue_code", cat="dev", title="Revue de code FR éèà")
    src.description = "Description café"
    src.context = "Contexte synthétique"
    src.source = "synthétique"
    src.tags = ["code"]
    src.expected_result = "Résultat attendu"
    src.variables = ["PROJET"]
    src.variants["claude"].notes = "les notes"
    src.variants["claude"].system_prompt = "le system"
    src.variants["claude"].prompt = "Body {{PROJET}}"
    md = tmp_path / "src.md"
    from promptforge.core.library import render_prompt_markdown
    md.write_text(render_prompt_markdown(src, src.variants["claude"]), encoding="utf-8")
    r = lib.import_markdown(md, "dev")
    assert r.title == src.title
    assert r.variants["claude"].prompt == src.variants["claude"].prompt
    assert r.variants["claude"].system_prompt == src.variants["claude"].system_prompt
    assert r.variants["claude"].notes == src.variants["claude"].notes
    assert r.expected_result == src.expected_result
    assert r.category == src.category
    assert r.description == src.description
    assert r.context == src.context
    assert r.source == src.source
    assert r.variables == ["PROJET"]


def test_restore_no_partial_and_rollback_on_copy_failure(tmp_path, monkeypatch):
    """Phase B: a copy failure leaves NO partial target and NO staging residue."""
    import shutil

    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    lib.save_favorites({"x"})
    b = lib.backup_library(label="r")
    target = tmp_path / "restore-target"
    # capture live library state to ensure it's untouched
    live_before = sorted(str(p) for p in (tmp_path / "data" / "library").rglob("*.json"))
    # force a copy failure mid-restore
    def boom(*a, **k):
        raise OSError("simulated copy failure")
    monkeypatch.setattr(shutil, "copytree", boom)
    with pytest.raises(OSError, match="simulated copy failure"):
        lib.restore_library(b, restore_into=target)
    assert not target.exists(), "no partial target after failed restore"
    assert not list(tmp_path.glob(".*.restoring.*")), "no staging residue"
    live_after = sorted(str(p) for p in (tmp_path / "data" / "library").rglob("*.json"))
    assert live_before == live_after, "live library preserved"


def test_restore_rollback_on_swap_failure(tmp_path, monkeypatch):
    """Phase B: swap (os.replace) failure rolls back; no partial target."""
    import os as _os

    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    b = lib.backup_library(label="r")
    target = tmp_path / "restore-target"
    def boom_replace(*a, **k):
        raise OSError("simulated swap failure")
    monkeypatch.setattr(_os, "replace", boom_replace)
    with pytest.raises(OSError, match="simulated swap failure"):
        lib.restore_library(b, restore_into=target)
    assert not target.exists()
    assert not list(tmp_path.glob(".*.restoring.*"))


def test_restore_rejects_manifest_path_escape(tmp_path, monkeypatch):
    """Phase B: manifest relpath with .. is refused; nothing restored."""
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    b = lib.backup_library(label="r")
    # tamper manifest relpath to escape prompts dir
    mp = b / "manifest.json"
    data = json.loads(mp.read_text(encoding="utf-8"))
    data.append({"relpath": "../../evil.json", "sha256": "x" * 64, "size": 0})
    mp.write_text(json.dumps(data), encoding="utf-8")
    target = tmp_path / "restore-target"
    with pytest.raises(PromptValidationError):
        lib.restore_library(b, restore_into=target)
    assert not target.exists()


def test_restore_corrupt_backup_no_target_and_no_partial(tmp_path, monkeypatch):
    """A corrupt backup is rejected before any output; nothing is restored."""
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x"))
    b = lib.backup_library(label="r")
    # corrupt the backed-up prompt AFTER manifest was written
    target_file = next((b / "prompts").rglob("x.json"))
    target_file.write_text(target_file.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    target = tmp_path / "restore-target"
    with pytest.raises(PromptValidationError, match="integrity check failed"):
        lib.restore_library(b, restore_into=target)
    assert not target.exists()
    assert not list(tmp_path.glob(".*.restoring.*"))


def test_restore_success_verified_and_repeatable(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib_data(tmp_path, "data")
    lib.save_prompt(_p("x", body="hello"))
    lib.save_favorites({"x"})
    b = lib.backup_library(label="r")
    t1 = tmp_path / "r1"
    t2 = tmp_path / "r2"
    r1 = lib.restore_library(b, restore_into=t1)
    assert (r1 / "dev" / "x.json").is_file()
    assert (r1 / "favorites.json").is_file()
    assert json.loads((r1 / "dev" / "x.json").read_text(encoding="utf-8"))["variants"]["claude"]["prompt"] == "hello"
    # repeatable into a NEW target
    r2 = lib.restore_library(b, restore_into=t2)
    assert (r2 / "dev" / "x.json").is_file()
    assert not list(tmp_path.glob(".*.restoring.*"))


def test_test_environment_is_isolated_from_real_user_data():
    import os

    from promptforge.core.paths import user_data_dir
    assert "promptforge-isolated-user-data" in os.environ["PROMPTFORGE_DATA_DIR"]
    assert "promptforge-isolated-user-data" in str(user_data_dir())


def test_replace_prompt_rename_collision_preserves_both(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "backups"))
    lib = _lib(tmp_path)
    lib.save_prompt(_p("prompt_a", body="A original"))
    lib.save_prompt(_p("prompt_b", body="B original"))
    old_a = lib.get_prompt("prompt_a")
    renamed = _p("prompt_b", body="A renamed onto B")
    with pytest.raises(PromptValidationError, match="collision"):
        lib.replace_prompt(old_a, renamed)
    lib.reload()
    assert lib.get_prompt("prompt_a").variants["claude"].prompt == "A original"
    assert lib.get_prompt("prompt_b").variants["claude"].prompt == "B original"
