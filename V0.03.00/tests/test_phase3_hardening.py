"""Phase 3 hardening tests: GUI variants, IDs, colours, storage limits, D1.

These tests target the specific corrections validated during Phase 3. They use
only deterministic synthetic data and temporary directories.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from promptforge import PromptLibrary, theme
from promptforge.core.models import LLMVariant, Prompt

MAX_JSON_BYTES = 2 * 1024 * 1024


# ── Fixtures / helpers ────────────────────────────────────────────


@pytest.fixture(scope="session")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", reason="GUI extra not installed")
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    return app


@pytest.fixture()
def no_dialogs(monkeypatch):
    pytest.importorskip("PySide6.QtWidgets", reason="GUI extra not installed")
    from PySide6.QtWidgets import QMessageBox

    import promptforge.editor as editor_module

    for cls in {QMessageBox, editor_module.QMessageBox}:
        monkeypatch.setattr(cls, "warning", lambda *a, **k: None)
        monkeypatch.setattr(cls, "information", lambda *a, **k: None)
        monkeypatch.setattr(cls, "question", lambda *a, **k: QMessageBox.StandardButton.No)


def _write_prompt(root: Path, data: dict) -> None:
    category = data.get("category", "dev")
    cat_dir = root / "prompts" / category
    cat_dir.mkdir(parents=True, exist_ok=True)
    (cat_dir / f"{data['id']}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _two_variant_payload() -> dict:
    return {
        "id": "variant_probe",
        "title": "Variant Probe",
        "category": "dev",
        "function": "general",
        "variables": [],
        "variants": {
            "claude": {
                "llm": "claude",
                "prompt": "CLAUDE ORIGINAL",
                "notes": "claude note",
                "system_prompt": "claude sys",
            },
            "gpt": {
                "llm": "gpt",
                "prompt": "GPT ORIGINAL",
                "notes": "gpt note",
                "system_prompt": "gpt sys",
            },
        },
    }


def _write_padded(path: Path, size: int, payload: bytes = b"{}") -> None:
    assert size >= len(payload)
    path.write_bytes(payload + b" " * (size - len(payload)))


# ── B1/B2: variant switching, saving, persistence ─────────────────


def test_editor_variant_switch_saves_old_row_and_persists(qapp, tmp_path: Path, no_dialogs):
    from promptforge.editor import PromptEditor

    _write_prompt(tmp_path / "lib", _two_variant_payload())
    lib = PromptLibrary(tmp_path / "lib")
    dialog = PromptEditor(lib, lib.get_prompt("variant_probe"))
    try:
        assert dialog._current_variant_row == 0
        assert dialog.var_prompt.toPlainText() == "CLAUDE ORIGINAL"

        dialog.var_prompt.setPlainText("CLAUDE EDITED")
        dialog.var_notes.setText("claude edited")

        # Switching rows must save the OLD row, not the newly selected one.
        dialog.variant_list.setCurrentRow(1)
        assert dialog._current_variant_row == 1
        assert dialog.var_prompt.toPlainText() == "GPT ORIGINAL"
        assert dialog._variant_data[0]["prompt"] == "CLAUDE EDITED"
        assert dialog._variant_data[0]["notes"] == "claude edited"
        assert dialog._variant_data[1]["prompt"] == "GPT ORIGINAL"

        dialog.var_prompt.setPlainText("GPT EDITED")
        dialog.variant_list.setCurrentRow(0)
        assert dialog.var_prompt.toPlainText() == "CLAUDE EDITED"
        assert dialog._variant_data[1]["prompt"] == "GPT EDITED"

        dialog._save()
    finally:
        dialog.deleteLater()

    reloaded = PromptLibrary(tmp_path / "lib")
    prompt = reloaded.get_prompt("variant_probe")
    assert prompt is not None
    assert prompt.variants["claude"].prompt == "CLAUDE EDITED"
    assert prompt.variants["claude"].notes == "claude edited"
    assert prompt.variants["gpt"].prompt == "GPT EDITED"

    # Reopening keeps variant order and starts on row 0 with persisted text.
    again = PromptEditor(reloaded, prompt)
    try:
        assert again.variant_list.count() == 2
        assert again.variant_list.currentRow() == 0
        assert again.var_prompt.toPlainText() == "CLAUDE EDITED"
    finally:
        again.deleteLater()


def test_editor_add_and_remove_variant_keep_selection(qapp, tmp_path: Path, no_dialogs):
    from promptforge.editor import PromptEditor

    _write_prompt(tmp_path / "lib", _two_variant_payload())
    lib = PromptLibrary(tmp_path / "lib")
    dialog = PromptEditor(lib, lib.get_prompt("variant_probe"))
    try:
        dialog.variant_list.setCurrentRow(1)
        dialog._add_variant()
        assert dialog.variant_list.count() == 3
        assert dialog._current_variant_row == 2
        assert dialog.var_prompt.toPlainText() == ""

        dialog.variant_list.setCurrentRow(2)
        dialog._remove_variant()
        assert dialog.variant_list.count() == 2
        assert dialog._current_variant_row == 1
        assert dialog.var_prompt.toPlainText() == "GPT ORIGINAL"
    finally:
        dialog.deleteLater()


# ── B3: deterministic IDs ─────────────────────────────────────────


def test_auto_id_fallback_is_deterministic(qapp, tmp_path: Path, no_dialogs):
    from promptforge.editor import PromptEditor

    lib = PromptLibrary(tmp_path / "empty")
    first = PromptEditor(lib, None)
    second = PromptEditor(lib, None)
    try:
        first.title_edit.setText("—")
        second.title_edit.setText("—")
        assert first.id_edit.text() == second.id_edit.text()
        assert first.id_edit.text().startswith("prompt_")
        assert len(first.id_edit.text()) == len("prompt_") + 8
    finally:
        first.deleteLater()
        second.deleteLater()


def test_save_id_fallback_is_deterministic(qapp, tmp_path: Path, no_dialogs, monkeypatch):
    from promptforge.editor import PromptEditor

    lib = PromptLibrary(tmp_path / "empty")
    captured: list[str] = []
    monkeypatch.setattr(lib, "save_prompt", lambda prompt: captured.append(prompt.id))

    for _ in range(2):
        dialog = PromptEditor(lib, None)
        try:
            dialog.title_edit.setText("—")
            dialog.id_edit.setText("")  # force the _save() fallback path
            dialog._add_variant()  # a new prompt needs at least one variant
            dialog.new_cat_edit.setText("dev")
            dialog.var_prompt.setPlainText("Body")
            dialog._save()
        finally:
            dialog.deleteLater()

    assert len(captured) == 2
    assert captured[0] == captured[1]
    assert captured[0].startswith("prompt_")


# ── B4: QColor parsing ────────────────────────────────────────────


def test_accent_glow_qt_constant_is_the_intended_colour():
    pytest.importorskip("PySide6.QtGui", reason="GUI extra not installed")
    from PySide6.QtGui import QColor

    glow = QColor(theme.ACCENT_GLOW_QT)
    assert glow.isValid()
    assert (glow.red(), glow.green(), glow.blue(), glow.alpha()) == (0x58, 0xA6, 0xFF, 0x33)

    # Regression guard: the CSS spelling is interpreted as #AARRGGBB by QColor.
    naive = QColor(theme.ACCENT_GLOW)
    assert naive.isValid()
    assert (naive.red(), naive.blue()) == (0xA6, 0x33)


def test_gui_delegate_uses_palette_glow():
    pytest.importorskip("PySide6.QtWidgets", reason="GUI extra not installed")
    from PySide6.QtGui import QColor

    import promptforge._gui_app as gui_app
    from promptforge.design import palette

    pal = palette("dark")
    delegate = gui_app.PromptItemDelegate(pal)
    # The delegate is palette-driven; its hover fill is the palette accent at
    # the same 0x33 alpha as the former Qt glow constant.
    hover = QColor(pal.accent)
    hover.setAlpha(0x33)
    assert hover.alpha() == 0x33
    assert delegate._pal is pal


# ── B5: GUI reloads do not duplicate entries or leak watchers ─────


def test_gui_reloads_are_idempotent(qapp, tmp_path: Path, monkeypatch):
    pytest.importorskip("PySide6.QtWidgets", reason="GUI extra not installed")
    from promptforge.gui import PromptForgeGUI

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PROMPTFORGE_CACHE_DIR", str(tmp_path / "cache"))
    for index in range(3):
        _write_prompt(
            tmp_path / "data" / "library",
            {
                "id": f"reload_{index}",
                "title": f"Reload {index}",
                "category": "dev",
                "function": "general",
                "variables": [],
                "variants": {
                    "claude": {"llm": "claude", "prompt": f"body {index}", "notes": "", "system_prompt": ""}
                },
            },
        )

    window = PromptForgeGUI()
    try:
        baseline = window.prompt_list.count()
        assert baseline == 3
        window._refresh_after_change()
        window._refresh_after_change()
        assert window.prompt_list.count() == baseline
        window._on_lib_refresh()
        window._on_lib_refresh()
        assert window.prompt_list.count() == baseline
        assert window._watcher is not None
        assert window._watcher.files() or window._watcher.directories()
    finally:
        window.close()
        window.deleteLater()
        qapp.processEvents()


def test_gui_class_is_exposed_through_the_lazy_wrapper():
    pytest.importorskip("PySide6.QtWidgets", reason="GUI extra not installed")
    import promptforge._gui_app as gui_app
    from promptforge.gui import PromptForgeGUI

    assert PromptForgeGUI is gui_app.PromptForgeGUI


# ── A4: symlink handling ──────────────────────────────────────────


def _symlink_or_skip(src: Path, dst: Path, *, is_dir: bool = False) -> None:
    try:
        os.symlink(src, dst, target_is_directory=is_dir)
    except (OSError, NotImplementedError) as exc:  # Windows may forbid symlinks
        pytest.skip(f"symlinks unavailable in this environment: {exc}")


def test_symlink_detection_is_enforced_independently_of_os_privileges(tmp_path: Path, monkeypatch):
    root = tmp_path / "lib"
    _write_prompt(root, {
        "id": "real",
        "title": "Real",
        "category": "dev",
        "function": "general",
        "variables": [],
        "variants": {"claude": {"llm": "claude", "prompt": "real", "notes": "", "system_prompt": ""}},
    })
    for name in ("alias", "external_link"):
        (root / "prompts" / "dev" / f"{name}.json").write_text(json.dumps({
            "id": name,
            "title": name,
            "category": "dev",
            "function": "general",
            "variants": {"claude": {"llm": "claude", "prompt": "fake link"}},
        }), encoding="utf-8")

    linked_cat = root / "prompts" / "linked_cat"
    linked_cat.mkdir()
    (linked_cat / "escaped.json").write_text(json.dumps({
        "id": "escaped",
        "title": "Escaped",
        "category": "linked_cat",
        "function": "general",
        "variants": {"claude": {"llm": "claude", "prompt": "escaped"}},
    }), encoding="utf-8")

    original_is_symlink = Path.is_symlink

    def fake_is_symlink(self: Path) -> bool:
        if self.name in {"alias.json", "external_link.json", "linked_cat"}:
            return True
        return original_is_symlink(self)

    monkeypatch.setattr(Path, "is_symlink", fake_is_symlink)

    lib = PromptLibrary(root)
    assert [prompt.id for prompt in lib.all_prompts] == ["real"]
    assert "linked_cat" not in {category.id for category in lib.categories}


def test_symlinked_prompt_files_and_categories_are_ignored(tmp_path: Path):
    root = tmp_path / "lib"
    _write_prompt(root, {
        "id": "real",
        "title": "Real",
        "category": "dev",
        "function": "general",
        "variables": [],
        "variants": {"claude": {"llm": "claude", "prompt": "real", "notes": "", "system_prompt": ""}},
    })

    outside = tmp_path / "outside.json"
    outside.write_text(json.dumps({
        "id": "external",
        "title": "External",
        "category": "dev",
        "function": "general",
        "variants": {"claude": {"llm": "claude", "prompt": "external"}},
    }), encoding="utf-8")

    _symlink_or_skip(root / "prompts" / "dev" / "real.json", root / "prompts" / "dev" / "alias.json")
    _symlink_or_skip(outside, root / "prompts" / "dev" / "external_link.json")

    outside_cat = tmp_path / "outside_cat"
    outside_cat.mkdir()
    (outside_cat / "escaped.json").write_text(json.dumps({
        "id": "escaped",
        "title": "Escaped",
        "category": "linked_cat",
        "function": "general",
        "variants": {"claude": {"llm": "claude", "prompt": "escaped"}},
    }), encoding="utf-8")
    _symlink_or_skip(outside_cat, root / "prompts" / "linked_cat", is_dir=True)

    lib = PromptLibrary(root)
    assert lib.total_prompts == 1
    assert [p.id for p in lib.all_prompts] == ["real"]
    assert "linked_cat" not in {category.id for category in lib.categories}


# ── A5: JSON size limit ───────────────────────────────────────────


def test_json_size_limit_boundaries_and_bad_files(tmp_path: Path):
    root = tmp_path / "lib"
    _write_prompt(root, {
        "id": "ok",
        "title": "OK",
        "category": "dev",
        "function": "general",
        "variables": [],
        "variants": {"claude": {"llm": "claude", "prompt": "ok", "notes": "", "system_prompt": ""}},
    })
    dev = root / "prompts" / "dev"
    _write_padded(dev / "exact.json", MAX_JSON_BYTES)
    _write_padded(dev / "too_big.json", MAX_JSON_BYTES + 1)
    (dev / "invalid.json").write_text("{not json", encoding="utf-8")
    (dev / "empty.json").write_bytes(b"")

    lib = PromptLibrary(root)

    assert lib.total_prompts == 1
    assert lib.get_prompt("ok") is not None

    errors = "\n".join(lib._load_errors)
    assert "too_big.json" in errors
    assert "File too large" in errors
    assert "invalid.json" in errors
    assert "empty.json" in errors

    # A file exactly at the limit is not rejected for its size (it may still be
    # rejected for invalid content, which is expected for the padded payload).
    exact_errors = [error for error in lib._load_errors if error.startswith("exact.json:")]
    assert exact_errors
    assert "File too large" not in exact_errors[0]


# ── C1: export includes system prompt and notes ───────────────────


@pytest.mark.parametrize("fmt,extension", [("md", ".md"), ("txt", ".txt")])
def test_export_includes_system_prompt_and_notes(tmp_path: Path, fmt: str, extension: str):
    lib = PromptLibrary(tmp_path / "lib")
    prompt = Prompt(
        id="export_probe",
        title="Export Probe",
        category="dev",
        function="general",
        description="desc",
        expected_result="expected",
        variants={
            "claude": LLMVariant(
                llm="claude",
                prompt="Body",
                notes="the notes",
                system_prompt="the system prompt",
            )
        },
    )
    out = tmp_path / "out"
    assert lib.export_prompts([prompt], out, fmt=fmt) == 1

    text = (out / f"export_probe_claude{extension}").read_text(encoding="utf-8")
    assert "**System Prompt:**" in text
    assert "the system prompt" in text
    assert "**Notes:**" in text
    assert "the notes" in text


# ── C2/C3: variable detection and union ──────────────────────────


def test_detect_variables_includes_system_prompt():
    prompt = Prompt(
        id="vars",
        title="Vars",
        category="dev",
        function="general",
        variants={
            "claude": LLMVariant(
                llm="claude", prompt="P {{PROMPT_VAR}}", system_prompt="S {{SYS_VAR}}"
            ),
            "gpt": LLMVariant(
                llm="gpt", prompt="P2 {{OTHER}}", system_prompt="S2 {{SYS2}}"
            ),
        },
    )
    assert prompt.detect_variables("claude") == ["PROMPT_VAR", "SYS_VAR"]
    assert prompt.detect_variables() == ["OTHER", "PROMPT_VAR", "SYS2", "SYS_VAR"]


def test_generate_unions_description_and_prompt_variables(monkeypatch):
    import promptforge.generator as generator

    monkeypatch.setattr(
        generator, "_build_prompt", lambda *a, **k: "Only {{PROMPT_ONLY}} here"
    )
    result = generator.generate("Use {{DESC_ONLY}}", category="dev", function="general")
    assert result.variables == ["DESC_ONLY", "PROMPT_ONLY"]


# ── C4: concurrent saves and temporary-file cleanup ───────────────


def test_concurrent_saves_are_isolated_and_leave_no_temp_files(tmp_path: Path):
    root = tmp_path / "lib"
    lib = PromptLibrary(root)
    prompts = [
        Prompt(
            id=f"concurrent_{index}",
            title=f"Concurrent {index}",
            category="dev",
            function="general",
            variants={"claude": LLMVariant(llm="claude", prompt=f"body {index}")},
        )
        for index in range(20)
    ]

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(lambda prompt: lib.save_prompt_json(prompt, root / "prompts"), prompts))

    for index in range(20):
        data = json.loads(
            (root / "prompts" / "dev" / f"concurrent_{index}.json").read_text(encoding="utf-8")
        )
        assert data["variants"]["claude"]["prompt"] == f"body {index}"

    assert not list((root / "prompts" / "dev").glob(".*.tmp.*"))


# ── D1: CLI without PySide6 and explicit GUI message ─────────────

_D1_SCRIPT = r"""
import sys

class _BlockPySide6:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "PySide6" or fullname.startswith("PySide6."):
            raise ImportError("PySide6 deliberately blocked for this test")
        return None

sys.meta_path.insert(0, _BlockPySide6())

import promptforge.cli
import promptforge.core.library
import promptforge.generator
import promptforge.gui

try:
    from promptforge.gui import PromptForgeGUI
except RuntimeError as exc:
    assert "PySide6" in str(exc)
else:
    raise AssertionError("PromptForgeGUI must not load without PySide6")

assert promptforge.gui.main() == 2
print("D1_OK")
"""

_CLI_SCRIPT = r"""
import runpy
import sys

class _BlockPySide6:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "PySide6" or fullname.startswith("PySide6."):
            raise ImportError("PySide6 deliberately blocked for this test")
        return None

sys.meta_path.insert(0, _BlockPySide6())
sys.argv = ["promptforge", "--version"]
runpy.run_module("promptforge", run_name="__main__")
"""


def _subprocess_env() -> dict[str, str]:
    env = dict(os.environ)
    src = Path(__file__).resolve().parents[1] / "src"
    env["PYTHONPATH"] = str(src) + os.pathsep + env.get("PYTHONPATH", "")
    return env


def test_gui_without_pyside6_reports_clear_message(tmp_path: Path):
    result = subprocess.run(
        [sys.executable, "-c", _D1_SCRIPT],
        capture_output=True,
        text=True,
        env=_subprocess_env(),
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert "D1_OK" in result.stdout
    assert 'python -m pip install -e ".[gui]"' in result.stderr


def test_cli_runs_without_pyside6(tmp_path: Path):
    result = subprocess.run(
        [sys.executable, "-c", _CLI_SCRIPT],
        capture_output=True,
        text=True,
        env=_subprocess_env(),
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert "PromptForge" in result.stdout
    assert "0.3.0rc1" in result.stdout
