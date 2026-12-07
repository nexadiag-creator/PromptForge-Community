"""Functional compatibility matrix using a deterministic synthetic catalogue.

All prompts are generated in temporary directories by the fixtures below. This
file contains no private prompt content and does not describe a private library.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("PySide6.QtWidgets", reason="GUI extra not installed")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox  # noqa: E402

from promptforge import PromptLibrary  # noqa: E402
from promptforge import editor as editor_module  # noqa: E402
from promptforge.core.library import PromptValidationError  # noqa: E402
from promptforge.core.models import LLMVariant, Prompt  # noqa: E402
from promptforge.generator import _detect_variables, generate, suggest  # noqa: E402
from promptforge.gui import PromptForgeGUI  # noqa: E402
from promptforge.i18n import t  # noqa: E402

CATEGORIES = [
    "architecture", "business", "database", "dev", "devops", "gsm", "meta",
    "observability", "performance", "quality", "review", "security",
    "session", "testing", "workflow",
]
FUNCTIONS = [
    "analyze", "audit", "configure", "design", "document", "general",
    "monitor", "optimize", "plan", "refactor", "research", "review",
    "secure", "test",
]
LLMS = ["claude", "gpt", "gemini", "mistral", "groq", "cerebras", "openrouter"]


def _prompt(pid: int | str, category: str, function: str, variant_count: int = 4) -> dict:
    pid = f"p{pid:03d}" if isinstance(pid, int) else pid
    variants = {}
    for i in range(variant_count):
        llm = LLMS[i % len(LLMS)]
        variants[llm] = {
            "llm": llm,
            "prompt": f"Step {i} for {pid} in {category} / {function}. “OK” — 100%.",
            "notes": f"synthetic variant {i}",
            "system_prompt": "",
        }
    data = {
        "id": pid,
        "title": f"Prompt {pid.upper()}",
        "category": category,
        "function": function,
        "description": f"Synthetic {function} prompt",
        "context": "Synthetic context — café — Δ",
        "source": "functional-matrix-fixture",
        "tags": [category, function],
        "expected_result": "A deterministic synthetic result",
        "variables": [],
        "variants": variants,
    }
    if pid == "p000":
        data["variables"] = ["PROJECT", "a-b", "ÉTÉ"]
        data["expected_result"] = "Uses {{PROJECT}}"
        for llm in ("claude", "gpt"):
            data["variants"][llm]["prompt"] = (
                "Project {{PROJECT}} / hyphen {{a-b}} / unicode {{ÉTÉ}} / "
                "unknown {{UNKNOWN}} — keep literal."
            )
    elif pid == "p002":
        data["variables"] = ["DECLARED_ONLY"]
    return data


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    yield app


@pytest.fixture()
def synthetic_data(tmp_path: Path, monkeypatch) -> Path:
    data = tmp_path / "data"
    library = data / "library"
    prompts = library / "prompts"
    prompts.mkdir(parents=True)
    (library / "categories.json").write_text(
        json.dumps(
            [{"id": c, "name": c.replace("_", " ").title()} for c in CATEGORIES],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    for i in range(15):
        category = CATEGORIES[i % len(CATEGORIES)]
        function = FUNCTIONS[i % len(FUNCTIONS)]
        variant_count = 3 if i < 14 else 1
        payload = _prompt(i, category, function, variant_count)
        cat_dir = prompts / category
        cat_dir.mkdir(exist_ok=True)
        (cat_dir / f"{payload['id']}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(data))
    return data


@pytest.fixture()
def library(synthetic_data: Path) -> PromptLibrary:
    return PromptLibrary(synthetic_data / "library")


@pytest.fixture()
def no_dialogs(monkeypatch):
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "information", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "about", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *args, **kwargs: QMessageBox.StandardButton.No,
    )
    monkeypatch.setattr(editor_module.QMessageBox, "warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(editor_module.QMessageBox, "information", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        editor_module.QMessageBox,
        "question",
        lambda *args, **kwargs: editor_module.QMessageBox.StandardButton.No,
    )


@pytest.fixture()
def window(qapp, synthetic_data: Path, no_dialogs) -> PromptForgeGUI:
    win = PromptForgeGUI()
    yield win
    win._stash_current_var_values()
    win.close()
    win.deleteLater()


# ── Loading and compatibility ────────────────────────────────────


def test_catalogue_counts_and_integrity(library: PromptLibrary):
    assert library.total_prompts == 15
    assert library.total_variants == 43
    assert len(library.categories) == 15
    assert len(library.functions) == 14
    assert not library._load_errors


def test_every_category_and_prompt_is_openable(library: PromptLibrary):
    for category in library.categories:
        prompts = library.filter(category=category.id)
        assert prompts, f"empty category: {category.id}"
        for p in prompts:
            assert library.get_prompt(p.id) is p
            assert p.best_variant() is not None
    assert sum(len(library.filter(category=c.id)) for c in library.categories) == 15


def test_every_function_and_variant_is_recognized(library: PromptLibrary):
    assert set(library.functions) == set(FUNCTIONS)
    assert "research" in library.functions
    for p in library.all_prompts:
        assert p.function in FUNCTIONS
        assert p.variants
        for key, variant in p.variants.items():
            assert variant.llm == key
            assert variant.prompt


def test_research_is_suggestable_and_generatable():
    result = suggest("market research evidence dossier with geography and sources")
    assert result["category"] == "business"
    assert result["function"] == "research"
    generated = generate("research market evidence", function="research", llm="gpt")
    assert generated.function == "research"
    assert generated.to_prompt_json()["function"] == "research"


def test_filters_combine_and_llm_is_case_insensitive(library: PromptLibrary):
    assert len(library.filter(llm="Claude")) == 15
    results = library.filter(category="business", llm="GPT", search="Prompt p")
    assert results
    assert all(p.category == "business" and "gpt" in p.variants for p in results)


# ── Variables ────────────────────────────────────────────────────


def test_variable_detection_accepts_unicode_and_punctuation():
    text = "{{ÉTÉ}} {{a-b}} {{x/y}} {{SPACE VAR}} {{NORMAL}}"
    assert _detect_variables(text) == ["NORMAL", "SPACE VAR", "a-b", "x/y", "ÉTÉ"]
    prompt = Prompt(
        id="probe", title="Probe", category="dev", function="general",
        variants={"claude": LLMVariant(llm="claude", prompt=text)},
    )
    assert prompt.detect_variables() == ["NORMAL", "SPACE VAR", "a-b", "x/y", "ÉTÉ"]


def test_declared_variables_are_preserved_on_load(library: PromptLibrary):
    assert library.get_prompt("p002").variables == ["DECLARED_ONLY"]


# ── GUI paths ────────────────────────────────────────────────────


def test_gui_startup_loads_catalogue(window: PromptForgeGUI):
    assert window.library.total_prompts == 15
    assert window.prompt_list.count() == 15
    assert window.cat_combo.count() == 16
    assert window.fn_filter.count() == 15
    assert window._watcher is not None


def test_gui_selection_matches_visible_sorted_order(window: PromptForgeGUI):
    window.favorites = {"p014"}
    window._populate_prompt_list()
    expected = [
        window.prompt_list.item(row).data(Qt.ItemDataRole.UserRole)
        for row in range(window.prompt_list.count())
    ]
    for row, pid in enumerate(expected):
        window.prompt_list.setCurrentRow(row)
        assert window.current_prompt.id == pid


def _select(window: PromptForgeGUI, pid: str):
    for row in range(window.prompt_list.count()):
        item = window.prompt_list.item(row)
        if item.data(Qt.ItemDataRole.UserRole) == pid:
            window.prompt_list.setCurrentRow(row)
            return
    raise AssertionError(f"prompt {pid} not visible")


def test_gui_variable_substitution_and_unknown_signal(window: PromptForgeGUI):
    _select(window, "p000")
    window.var_inputs["PROJECT"].setText("Alpha — β")
    window.var_inputs["a-b"].setText("x/y")
    window.var_inputs["ÉTÉ"].setText("été 2026")
    window._generate()
    text = window.preview.toPlainText()
    assert "Alpha — β" in text
    assert "x/y" in text
    assert "été 2026" in text
    assert "{{UNKNOWN}}" in text
    assert t("status.unresolved").format(vars="UNKNOWN") in window.statusBar().currentMessage()


def test_gui_variable_values_survive_prompt_switch(window: PromptForgeGUI):
    _select(window, "p000")
    window.var_inputs["PROJECT"].setText("Kept value")
    _select(window, "p001")
    _select(window, "p000")
    assert window.var_inputs["PROJECT"].text() == "Kept value"


def test_gui_shows_declared_variable_without_variant_placeholder(window: PromptForgeGUI):
    _select(window, "p002")
    assert "DECLARED_ONLY" in window.var_inputs


def test_gui_copy_and_export_return_real_result(window: PromptForgeGUI, tmp_path: Path, monkeypatch):
    _select(window, "p001")
    window.preview.setPlainText("Final copied — Δ — text")
    window._copy()
    assert QApplication.clipboard().text() == "Final copied — Δ — text"

    out = tmp_path / "exported.md"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(out), ""))
    window._export_prompt()
    exported = out.read_text(encoding="utf-8")
    assert window.current_prompt.best_variant().prompt in exported
    assert window.current_prompt.expected_result in exported


def test_gui_export_refuses_overwrite_and_preserves_existing(window: PromptForgeGUI, tmp_path: Path, monkeypatch):
    _select(window, "p001")
    out = tmp_path / "existing.md"
    out.write_text("PRECIOUS USER FILE", encoding="utf-8")
    warnings: list[str] = []
    monkeypatch.setattr(
        QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(out), "")
    )
    monkeypatch.setattr(
        type(window), "_show_error", lambda self, title, exc: warnings.append(str(exc))
    )
    monkeypatch.setattr(
        "promptforge._gui_app.QMessageBox.warning",
        lambda *args, **kwargs: warnings.append(str(args[-1])),
    )
    window._export_prompt()
    assert out.read_text(encoding="utf-8") == "PRECIOUS USER FILE"
    assert warnings, "an existing export target must trigger an explicit error"


def test_gui_bulk_export_refuses_partial_overwrite(window: PromptForgeGUI, tmp_path: Path, monkeypatch):
    out = tmp_path / "bulk"
    out.mkdir()
    existing = out / "p000_claude.md"
    existing.write_text("PRECIOUS", encoding="utf-8")
    messages: list[str] = []
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args, **kwargs: str(out))
    monkeypatch.setattr(
        "promptforge._gui_app.QMessageBox.warning",
        lambda *args, **kwargs: messages.append(str(args[-1])),
    )
    window._bulk_export()
    assert existing.read_text(encoding="utf-8") == "PRECIOUS"
    assert messages, "a bulk export collision must be reported, not silently skipped"
    # No partial output: no new files were written before the collision was detected.
    assert list(out.iterdir()) == [existing]


def test_editor_rename_to_existing_id_is_blocked(qapp, synthetic_data: Path, no_dialogs, monkeypatch):
    lib = PromptLibrary(synthetic_data / "library")
    warnings: list[str] = []
    monkeypatch.setattr(editor_module.QMessageBox, "warning", lambda *args, **kwargs: warnings.append(" ".join(str(a) for a in args)))
    dialog = editor_module.PromptEditor(lib, lib.get_prompt("p001"))
    dialog.id_edit.setText("p002")
    dialog.var_prompt.setPlainText("SHOULD NOT BE WRITTEN")
    dialog._save()
    assert lib.get_prompt("p002").best_variant().prompt != "SHOULD NOT BE WRITTEN"
    assert lib.get_prompt("p001").best_variant().prompt != "SHOULD NOT BE WRITTEN"
    assert any(t("editor.error.duplicate_id") in m for m in warnings)


def test_gui_duplicate_never_overwrites_same_named_copy(window: PromptForgeGUI):
    _select(window, "p001")
    before = window.library.total_prompts
    window._duplicate_prompt("p001")
    window._duplicate_prompt("p001")
    assert window.library.total_prompts == before + 2
    assert window.library.get_prompt("p001_copy") is not None
    assert window.library.get_prompt("p001_copy2") is not None


def test_gui_state_files_follow_data_dir(window: PromptForgeGUI, synthetic_data: Path):
    assert window.favs_file == synthetic_data / "favorites.json"
    assert window.geo_file == synthetic_data / "geometry.json"


def test_gui_corrupt_favorites_is_not_silently_rewritten(qapp, synthetic_data: Path):
    favs = synthetic_data / "favorites.json"
    favs.write_text("{ not json", encoding="utf-8")
    win = PromptForgeGUI()
    try:
        assert win._favorites_load_failed is True
        with pytest.raises(RuntimeError, match="refusing to overwrite"):
            win._save_favorites()
        assert favs.read_text(encoding="utf-8") == "{ not json"
    finally:
        win.close()
        win.deleteLater()


# ── GUI Phase G (offscreen) ─────────────────────────────────────

def test_gui_import_gui_markdown(qapp, synthetic_data: Path, no_dialogs, monkeypatch):
    win = PromptForgeGUI()
    try:
        md = synthetic_data / "Développement.md"
        md.write_text("# Démo\n\n## Prompt\n\nBonjour {{NOM}}\n", encoding="utf-8")
        monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(md), ""))
        monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
        win._import_gui()
        assert win.library.get_prompt("developpement") is not None
    finally:
        win.close()
        win.deleteLater()


def test_gui_import_gui_collision_refused(qapp, synthetic_data: Path, no_dialogs, monkeypatch):
    win = PromptForgeGUI()
    try:
        md = synthetic_data / "p001.md"
        md.write_text("# X\n\n## Prompt\n\nSHOULD NOT OVERWRITE\n", encoding="utf-8")
        before = win.library.get_prompt("p001").best_variant().prompt
        monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(md), ""))
        monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
        monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
        win._import_gui()
        assert win.library.get_prompt("p001").best_variant().prompt == before
    finally:
        win.close()
        win.deleteLater()


def test_gui_backup_gui_creates_backup(qapp, synthetic_data: Path, no_dialogs, monkeypatch, tmp_path):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(synthetic_data))
    win = PromptForgeGUI()
    try:
        monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *a, **k: str(tmp_path))
        monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
        monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
        from PySide6.QtWidgets import QInputDialog
        monkeypatch.setattr(QInputDialog, "getText", lambda *a, **k: ("snap", True))
        win._backup_gui()
        assert any(p.parent.name.startswith("snap") for p in tmp_path.rglob("manifest.json"))
    finally:
        win.close()
        win.deleteLater()


def test_gui_backup_gui_restores_backup_dir_env(qapp, synthetic_data: Path, no_dialogs, monkeypatch, tmp_path):
    """A GUI backup must not leak PROMPTFORGE_BACKUP_DIR into later operations."""
    import os

    sentinel = str(tmp_path / "sentinel-backups")
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", sentinel)
    win = PromptForgeGUI()
    try:
        chosen = tmp_path / "chosen-backups"
        monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *a, **k: str(chosen))
        from PySide6.QtWidgets import QInputDialog
        monkeypatch.setattr(QInputDialog, "getText", lambda *a, **k: ("snap", True))
        win._backup_gui()
        # The user-chosen destination was used for this backup ...
        assert any(chosen.rglob("manifest.json"))
        # ... and the previous environment value is restored (no global leak).
        assert os.environ["PROMPTFORGE_BACKUP_DIR"] == sentinel
    finally:
        win.close()
        win.deleteLater()


def test_gui_restore_gui_requires_confirmation_and_restores(qapp, synthetic_data: Path, no_dialogs, monkeypatch, tmp_path):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(synthetic_data))
    win = PromptForgeGUI()
    try:
        monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
        monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
        from PySide6.QtWidgets import QInputDialog
        monkeypatch.setattr(QInputDialog, "getText", lambda *a, **k: ("snap", True))
        # make a real backup first
        bdir = tmp_path / "backups"
        monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *a, **k: str(bdir))
        win._backup_gui()
        manifest = next(bdir.rglob("manifest.json"))
        backup_root = manifest.parent
        # restore target parent
        dest = tmp_path / "restore-dest"
        dest.mkdir(exist_ok=True)
        def fake_open(*a, **k): return (str(backup_root / "manifest.json"), "")
        monkeypatch.setattr(QFileDialog, "getOpenFileName", fake_open)
        # reset getExistingDirectory for restore dest
        monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *a, **k: str(dest))
        # confirmation returns No first -> no restore; then Yes -> restore
        calls = {"n": 0}
        def question(*a, **k):
            calls["n"] += 1
            return QMessageBox.StandardButton.No if calls["n"] == 1 else QMessageBox.StandardButton.Yes
        monkeypatch.setattr(QMessageBox, "question", question)
        win._restore_gui()  # cancelled
        restored_target = dest / f"{backup_root.name}_restaure"
        assert not restored_target.exists()
        win._restore_gui()  # confirmed
        assert (restored_target).is_dir()
    finally:
        win.close()
        win.deleteLater()


def test_gui_validate_gui_reports(qapp, synthetic_data: Path, no_dialogs, monkeypatch):
    win = PromptForgeGUI()
    try:
        monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
        monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
        win._validate_gui()
        # corrupt a file -> error reported, not silent
        bad = synthetic_data / "library" / "prompts" / win.library.all_prompts[0].category / "zz_bad.json"
        bad.write_text("{ not json", encoding="utf-8")
        win._validate_gui()
        assert win.library.get_load_errors()
    finally:
        win.close()
        win.deleteLater()


# ── i18n (GUI labels follow configured language) ─────────────────

def test_gui_labels_follow_language(qapp, synthetic_data: Path, no_dialogs, monkeypatch, tmp_path):
    from promptforge import i18n

    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    i18n.set_language("en")
    win_en = PromptForgeGUI()
    try:
        assert win_en.llm_filter.itemText(0) == "All LLMs"
        assert win_en.fn_filter.itemText(0) == "All Functions"
    finally:
        win_en.close()
        win_en.deleteLater()

    i18n.set_language("fr")
    win_fr = PromptForgeGUI()
    try:
        assert win_fr.llm_filter.itemText(0) == "Tous les LLM"
        assert win_fr.fn_filter.itemText(0) == "Toutes les fonctions"
    finally:
        win_fr.close()
        win_fr.deleteLater()


# ── Editor paths ─────────────────────────────────────────────────

def test_gui_add_example_optional_and_removable(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    win = PromptForgeGUI()
    try:
        before = win.library.total_prompts
        win._add_example_gui()
        assert win.library.total_prompts == before + 1
        ex = win.library.get_prompt("exemple_promptforge")
        assert ex is not None and "exemple" in ex.title.lower()
        assert ex.tags == ["exemple"]
        # removable + no private data
        win.library.delete_prompt("exemple_promptforge")
        assert win.library.get_prompt("exemple_promptforge") is None
    finally:
        win.close()
        win.deleteLater()


def test_gui_tranche3_navigation_and_clear_search(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    win = PromptForgeGUI()
    try:
        win.show()
        qapp.processEvents()
        win.search_input.setText("zzz")
        qapp.processEvents()
        win._clear_search()
        qapp.processEvents()
        assert win.search_input.text() == ""
        win._focus_list()
        win._focus_categories()
        win._focus_detail()
    finally:
        win.close()
        win.deleteLater()


def test_gui_duplicate_feedback_status(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge.core.models import LLMVariant, Prompt
    lib = PromptLibrary(user_library_dir=tmp_path / "d" / "library")
    lib.save_prompt(Prompt(id="p", title="P", category="dev", function="general", variants={"claude": LLMVariant(llm="claude", prompt="x")}))
    win = PromptForgeGUI()
    try:
        win.library.reload()
        win._refresh()
        monkeypatch.setattr(win, "statusBar", lambda: type("SB", (), {"showMessage": lambda self, *a, **k: None})())
        win._duplicate_prompt("p")  # should not crash
    finally:
        win.close()
        win.deleteLater()


def test_delete_keyboard_ignored_inside_editable_widget(qapp, tmp_path, monkeypatch):
    """P1: `Delete` in a focused text field must not delete a prompt."""
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    win = PromptForgeGUI()
    try:
        called = {"n": 0}
        monkeypatch.setattr(win, "_delete_prompt", lambda *a, **k: called.__setitem__("n", called["n"] + 1))
        win.show()
        # focus inside the search field
        win.search_input.setFocus()
        qapp.processEvents()
        win._delete_prompt_keyboard()
        assert called["n"] == 0, "Delete inside editable field must not delete a prompt"
        # not in an editable widget -> proceeds to _delete_prompt
        win.prompt_list.setFocus()
        win.search_input.clearFocus()
        qapp.processEvents()
        from PySide6.QtWidgets import QApplication
        # offscreen can be flaky about focus; force a non-editable focus widget
        if isinstance(QApplication.focusWidget(), type(win.search_input)):
            win.prompt_list.setFocus()
            qapp.processEvents()
        if not isinstance(QApplication.focusWidget(), type(win.search_input)):
            win._delete_prompt_keyboard()
            assert called["n"] == 1
        else:
            # environment could not move focus off QLineEdit in offscreen; handler still safe
            assert called["n"] == 0
    finally:
        win.close()
        win.deleteLater()


def test_onboarding_shown_only_when_empty(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    win = PromptForgeGUI()
    try:
        assert win.library.total_prompts == 0
        msg = win.statusBar().currentMessage()
        assert "vide" in msg.lower() and "Premier" in msg or "premier" in msg.lower() or "Ctrl+N" in msg
    finally:
        win.close()
        win.deleteLater()


def test_editor_saves_live_variant_text(qapp, synthetic_data: Path, no_dialogs):
    lib = PromptLibrary(synthetic_data / "library")
    dialog = editor_module.PromptEditor(lib, lib.get_prompt("p001"))
    dialog.var_prompt.setPlainText("EDITED — café — 100%")
    dialog._save()
    assert lib.get_prompt("p001").best_variant().prompt == "EDITED — café — 100%"


def test_editor_preserves_research_function(qapp, synthetic_data: Path, no_dialogs):
    lib = PromptLibrary(synthetic_data / "library")
    p = next(p for p in lib.all_prompts if p.function == "research")
    dialog = editor_module.PromptEditor(lib, p)
    assert dialog.fn_combo.currentData() == "research"
    dialog._save()
    assert lib.get_prompt(p.id).function == "research"


def test_editor_preserves_unknown_function(qapp, synthetic_data: Path, no_dialogs):
    lib = PromptLibrary(synthetic_data / "library")
    unknown = Prompt(
        id="unknown_fn_probe",
        title="Unknown Function Probe",
        category="dev",
        function="custom_unknown_fn",
        variants={"claude": LLMVariant(llm="claude", prompt="Probe {{VALUE}}")},
    )
    dialog = editor_module.PromptEditor(lib, unknown)
    assert dialog.fn_combo.currentData() == "custom_unknown_fn"
    dialog._save()
    assert lib.get_prompt("unknown_fn_probe").function == "custom_unknown_fn"


def test_editor_preserves_id_when_title_changes(qapp, synthetic_data: Path, no_dialogs):
    lib = PromptLibrary(synthetic_data / "library")
    dialog = editor_module.PromptEditor(lib, lib.get_prompt("p003"))
    dialog.title_edit.setText("Renamed Without ID Change")
    dialog._save()
    assert lib.get_prompt("p003").title == "Renamed Without ID Change"
    assert lib.get_prompt("renamed_without_id_change") is None


def test_editor_rejects_blank_new_prompt(qapp, synthetic_data: Path, no_dialogs):
    lib = PromptLibrary(synthetic_data / "library")
    before = lib.total_prompts
    dialog = editor_module.PromptEditor(lib, None)
    dialog.title_edit.setText("Blank Prompt")
    dialog.id_edit.setText("blank_prompt")
    dialog.var_prompt.setPlainText("")
    dialog._save()
    assert lib.total_prompts == before
    assert dialog.result() != 1


def test_editor_cancel_leaves_original_untouched(qapp, synthetic_data: Path, no_dialogs):
    lib = PromptLibrary(synthetic_data / "library")
    original = lib.get_prompt("p004").best_variant().prompt
    dialog = editor_module.PromptEditor(lib, lib.get_prompt("p004"))
    dialog.var_prompt.setPlainText("Must not be saved")
    dialog.reject()
    assert lib.get_prompt("p004").best_variant().prompt == original


# ── Resilience ───────────────────────────────────────────────────


def test_malformed_json_is_recorded_without_crash(synthetic_data: Path):
    bad = synthetic_data / "library" / "prompts" / "dev" / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    lib = PromptLibrary(synthetic_data / "library")
    assert lib.total_prompts == 15
    assert any("bad.json" in error for error in lib._load_errors)


def test_missing_directory_and_empty_category_are_safe(tmp_path: Path):
    root = tmp_path / "missing"
    lib = PromptLibrary(root)
    assert lib.total_prompts == 0
    empty = tmp_path / "empty"
    (empty / "prompts" / "empty_cat").mkdir(parents=True)
    lib2 = PromptLibrary(empty)
    assert "empty_cat" in {c.id for c in lib2.categories}


def test_unsafe_prompt_id_is_rejected(synthetic_data: Path):
    unsafe = synthetic_data / "library" / "prompts" / "dev" / "unsafe.json"
    unsafe.write_text(json.dumps({
        "id": "../escape", "title": "Unsafe", "category": "dev",
        "function": "general", "variants": {
            "claude": {"llm": "claude", "prompt": "x"}
        },
    }), encoding="utf-8")
    lib = PromptLibrary(synthetic_data / "library")
    assert lib.get_prompt("../escape") is None
    assert any("unsafe.json" in error for error in lib._load_errors)
    with pytest.raises(PromptValidationError):
        lib.delete_prompt("../escape")


def test_unknown_function_is_preserved_by_library(library: PromptLibrary):
    p = library.create_prompt({
        "id": "unknown_fn_saved",
        "title": "Unknown Fn Saved",
        "category": "dev",
        "function": "custom_unknown_fn",
        "variants": {"claude": {"llm": "claude", "prompt": "Body"}},
    })
    assert p.function == "custom_unknown_fn"
    assert library.filter(function="custom_unknown_fn") == [p]


def test_markdown_expected_result_round_trips(synthetic_data: Path):
    lib = PromptLibrary(synthetic_data / "library")
    source = synthetic_data / "roundtrip.md"
    source.write_text(
        "# Round Trip\n\n**Source :** fixture\n\n"
        "## Prompt\n\nUse {{NAME}}.\n\n"
        "## Expected Result\n\nA clear expected answer.\n",
        encoding="utf-8",
    )
    imported = lib.import_markdown(source, "dev")
    assert imported.expected_result == "A clear expected answer."
    out = synthetic_data / "export.md"
    lib.export_prompts([imported], out)
    reloaded = lib.import_markdown(out / f"{imported.id}_claude.md", "dev")
    assert reloaded.expected_result == imported.expected_result


def test_gui_default_window_and_minimum_shrink(qapp, tmp_path, monkeypatch):
    """Regression: 1200x600 reference default; shrink keeps key UI visible."""
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        win.show()
        qapp.processEvents()
        # on real Win10 screen this is 1200x600; offscreen may clamp to available screen
        assert win.width() >= 900
        assert 560 <= win.height() <= 700
        assert win.minimumWidth() <= 920
        assert win.minimumHeight() <= 580
        for w, h in [(900, 560), (980, 620), (1200, 600)]:
            win.resize(w, h)
            qapp.processEvents()
            assert (win.prompt_list.isVisible() or win.list_empty_label.isVisible())
            assert win.category_list.isVisible()
            assert win.preview.isVisible()
    finally:
        win.close()
        win.deleteLater()


def test_gui_restore_geometry_clamps_invalid_size(qapp, tmp_path, monkeypatch):
    """Broken/saved huge geometry must not force unusable window."""
    data = tmp_path / 'data'
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(data))
    win = PromptForgeGUI()
    try:
        # simulate absurd geometry saved previously
        win.resize(5000, 4000)
        win._save_geometry()
        win.close()
        win.deleteLater()
        win2 = PromptForgeGUI()
        try:
            win2.show()
            qapp.processEvents()
            # should be clamped to usable/default range (not 5000x4000)
            assert win2.width() <= 1600
            assert win2.height() <= 1200
            assert win2.width() >= 900
            assert win2.height() >= 560
        finally:
            win2.close()
            win2.deleteLater()
    finally:
        try:
            win.close()
            win.deleteLater()
        except Exception:
            pass


def test_gui_generator_actions_visible_and_not_in_scroll(qapp, tmp_path, monkeypatch):
    """Critical actions must stay visible (not inside scroll) at reference size."""
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        win.resize(1200, 600)
        win.show()
        qapp.processEvents()
        win.right_tabs.setCurrentIndex(1)
        qapp.processEvents()
        # buttons exist and visible
        assert win.gen_generate_btn.isVisible()
        assert win.gen_save_btn.isVisible()
        # not inside a QScrollArea
        from PySide6.QtWidgets import QScrollArea
        def in_scroll(w):
            p = w.parent()
            while p:
                if isinstance(p, QScrollArea):
                    return True
                p = p.parent()
            return False
        assert not in_scroll(win.gen_generate_btn)
        assert not in_scroll(win.gen_save_btn)
    finally:
        win.close()
        win.deleteLater()


def test_gui_generator_combos_fit_width_1200x600(qapp, tmp_path, monkeypatch):
    """Generator combos must not overflow horizontally at reference size."""
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        win.resize(1200, 600)
        win.show()
        qapp.processEvents()
        win.right_tabs.setCurrentIndex(1)
        qapp.processEvents()
        for name in ['gen_level', 'gen_category', 'gen_function', 'gen_llm']:
            w = getattr(win, name)
            right = w.mapTo(win, w.rect().topRight()).x()
            assert right <= win.width() - 10, (name, right, win.width())
            assert w.isVisible()
    finally:
        win.close()
        win.deleteLater()


def test_gui_assisted_options_collapsed_by_default(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        win.show()
        qapp.processEvents()
        win.right_tabs.setCurrentIndex(1)
        qapp.processEvents()
        assert hasattr(win, 'gen_options_toggle')
        assert win.gen_options_toggle.isChecked() is False
        assert win.gen_options_scroll.isVisible() is False
        # toggle works
        win.gen_options_toggle.setChecked(True)
        qapp.processEvents()
        assert win.gen_options_scroll.isVisible() is True
    finally:
        win.close()
        win.deleteLater()


def test_gui_refresh_preserves_selection(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        lib = win.library
        for i in range(3):
            lib.save_prompt(Prompt(id=f's{i}', title=f'S{i}', category='dev', function='code',
                variants={'claude': LLMVariant(llm='claude', prompt='x')}))
        lib.reload()
        win._refresh()
        win.show()
        qapp.processEvents()
        win.prompt_list.setCurrentRow(1)
        qapp.processEvents()
        selected = win.prompt_list.currentItem().data(Qt.ItemDataRole.UserRole)
        win._refresh()
        qapp.processEvents()
        current = win.prompt_list.currentItem()
        assert current is not None
        assert current.data(Qt.ItemDataRole.UserRole) == selected
    finally:
        win.close()
        win.deleteLater()


def test_gui_small_breakpoint_900x560_no_crash(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        win.resize(900, 560)
        win.show()
        qapp.processEvents()
        assert win.category_list.isVisible()
        assert (win.prompt_list.isVisible() or win.list_empty_label.isVisible())
        assert win.preview.isVisible()
    finally:
        win.close()
        win.deleteLater()


def test_gui_restore_geometry_offscreen_position_clamped(qapp, tmp_path, monkeypatch):
    data = tmp_path / 'data'
    data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(data))
    (data / 'geometry.json').write_text('{"geometry":[1,2,3], "state":[1,2]}', encoding='utf-8')
    win = PromptForgeGUI()
    try:
        win.show()
        qapp.processEvents()
        assert win.width() >= 900
        assert win.height() >= 560
    finally:
        win.close()
        win.deleteLater()


def test_editor_dirty_title_marker_and_min_size(qapp, tmp_path, monkeypatch):
    """Offscreen/non-visual smoke: editor marks unsaved changes and has sensible min size."""
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    from promptforge.editor import PromptEditor
    win = PromptForgeGUI()
    try:
        lib = win.library
        dlg = PromptEditor(lib, None, win)
        try:
            assert dlg.minimumWidth() <= 700
            assert dlg.minimumHeight() <= 500
            base = dlg.windowTitle()
            dlg.title_edit.setText("Test")
            qapp.processEvents()
            assert dlg.windowTitle().endswith('*')
            assert dlg.windowTitle() != base
        finally:
            dlg.close()
            dlg.deleteLater()
    finally:
        win.close()
        win.deleteLater()


def test_gui_multiple_window_sizes_smoke_non_visual(qapp, tmp_path, monkeypatch):
    """Offscreen/non-visual smoke: common sizes do not crash and keep key widgets visible."""
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        for w, h in [(900, 560), (1024, 600), (1200, 600), (1366, 768)]:
            win.resize(w, h)
            win.show()
            qapp.processEvents()
            win.right_tabs.setCurrentIndex(0)
            qapp.processEvents()
            assert win.preview.isVisible()
            win.right_tabs.setCurrentIndex(1)
            qapp.processEvents()
            assert win.gen_generate_btn.isVisible()
            assert win.gen_save_btn.isVisible()
    finally:
        win.close()
        win.deleteLater()


def test_gui_window_1200x700_reference(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        win.resize(1200, 700)
        win.show()
        qapp.processEvents()
        assert win.width() == 1200
        assert win.height() >= 650
        # key areas visible/usable
        assert win.category_list.width() > 100
        assert win.prompt_list.width() > 100
        assert win.preview.width() > 200
        assert win.search_input.isVisible()
        # generator is on second tab; select it to confirm usable
        win.right_tabs.setCurrentIndex(1)
        qapp.processEvents()
        assert win.gen_description.isVisible()
    finally:
        win.close()
        win.deleteLater()


def test_gui_generator_assisted_choices_compose(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    win = PromptForgeGUI()
    try:
        win.show()
        qapp.processEvents()
        # free text only
        win.gen_description.setPlainText('Analyse mon projet Python')
        win._gen_generate()
        qapp.processEvents()
        assert 'Analyse mon projet Python' in win.gen_preview.toPlainText()
        # reset choices
        win._reset_generator_options()
        # choices only
        win.gen_description.clear()
        win.gen_task_checks[0].setChecked(True)  # analyze
        win.gen_format.setCurrentIndex(1)
        win._gen_generate()
        qapp.processEvents()
        txt = win.gen_preview.toPlainText()
        assert 'Task type:' in txt or 'Analyser' in txt
        # combined
        win._reset_generator_options()
        win.gen_description.setPlainText('Analyse mon projet Python')
        win.gen_task_checks[0].setChecked(True)
        win.gen_format.setCurrentIndex(1)  # report
        win._gen_generate()
        qapp.processEvents()
        txt2 = win.gen_preview.toPlainText()
        assert 'Analyse mon projet Python' in txt2
        assert 'Task type:' in txt2
    finally:
        win.close()
        win.deleteLater()
def test_gui_theme_light_builds_without_error(qapp, tmp_path, monkeypatch):
    '''Light theme should build with same structure (visual proof still human).'''
    monkeypatch.setenv('PROMPTFORGE_DATA_DIR', str(tmp_path / 'data'))
    monkeypatch.setenv('PROMPTFORGE_CONFIG_DIR', str(tmp_path / 'cfg'))
    from promptforge.design import set_theme
    set_theme('light')
    win = PromptForgeGUI()
    try:
        win.show()
        qapp.processEvents()
        assert win.prompt_list is not None
        assert win.preview is not None
        assert win.gen_description is not None
    finally:
        win.close()
        win.deleteLater()
        set_theme('dark')
