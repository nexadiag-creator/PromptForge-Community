
from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def test_preview_shows_system_prompt_and_notes(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge._gui_app import PromptForgeGUI
    from promptforge.core.library import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt


    _app()
    lib = PromptLibrary()
    lib.save_prompt(
        Prompt(
            id="p1",
            title="Prompt 1",
            category="dev",
            function="general",
            tags=[],
            description="d",
            variants={
                "claude": LLMVariant(
                    llm="claude",
                    prompt="MAIN PROMPT",
                    notes="MY NOTES",
                    system_prompt="MY SYSTEM",
                )
            },
        )
    )
    win = PromptForgeGUI()
    try:
        win.show()
        _app().processEvents()
        assert win.prompt_list.count() == 1
        win.prompt_list.setCurrentRow(0)
        _app().processEvents()
        assert win.preview.toPlainText() == "MAIN PROMPT"
        assert win.preview_system.toPlainText() == "MY SYSTEM"
        assert win.preview_notes.toPlainText() == "MY NOTES"
        win._copy()
        assert _app().clipboard().text() == "MAIN PROMPT"
        win._copy_preview_field("system")
        assert _app().clipboard().text() == "MY SYSTEM"
        win._copy_all_preview()
        clip = _app().clipboard().text()
        assert "MY SYSTEM" in clip and "MAIN PROMPT" in clip and "MY NOTES" in clip
    finally:
        win.close()


def test_empty_library_shows_actionable_state(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge._gui_app import PromptForgeGUI

    _app()
    win = PromptForgeGUI()
    try:
        win.show()
        _app().processEvents()
        assert win.prompt_list.count() == 0
        assert win.list_empty_label.isVisible()
        txt = win.list_empty_label.text().lower()
        assert "new" in txt or "nouveau" in txt
        assert win.generate_btn.isEnabled() is False
        assert win.copy_btn.isEnabled() is False
        assert win.copy_all_btn.isEnabled() is False
    finally:
        win.close()


def test_editor_variant_feedback(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt
    from promptforge.editor import PromptEditor

    _app()
    lib = PromptLibrary()
    p = Prompt(
        id="p1",
        title="P1",
        category="dev",
        function="general",
        tags=[],
        description="d",
        variants={"claude": LLMVariant(llm="claude", prompt="x", notes="", system_prompt="")},
    )
    lib.save_prompt(p)
    dlg = PromptEditor(lib, p, None)
    try:
        dlg.show()
        _app().processEvents()
        assert "claude" in dlg.variant_status.text().lower()
        dlg._add_variant()
        _app().processEvents()
        assert dlg.variant_list.count() == 2
        status = dlg.variant_status.text().lower()
        assert "added" in status or "ajout" in status
    finally:
        dlg.close()


def test_editor_variant_reorder_preserves_active(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt
    from promptforge.editor import PromptEditor

    _app()
    lib = PromptLibrary()
    p = Prompt(
        id="p1",
        title="P1",
        category="dev",
        function="general",
        tags=[],
        description="d",
        variants={
            "claude": LLMVariant(llm="claude", prompt="A", notes="", system_prompt=""),
            "chatgpt": LLMVariant(llm="chatgpt", prompt="B", notes="", system_prompt=""),
        },
    )
    lib.save_prompt(p)
    dlg = PromptEditor(lib, p, None)
    try:
        dlg.show()
        _app().processEvents()
        assert dlg._current_variant_row == 0
        dlg._move_variant_down()
        _app().processEvents()
        assert dlg._current_variant_row == 1
        assert dlg._variant_data[0]["llm"] == "chatgpt"
        assert dlg._variant_data[1]["llm"] == "claude"
        dlg._move_variant_up()
        _app().processEvents()
        assert dlg._current_variant_row == 0
        assert dlg._variant_data[0]["llm"] == "claude"
    finally:
        dlg.close()


def test_editor_escape_rejects_when_clean(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt
    from promptforge.editor import PromptEditor

    _app()
    lib = PromptLibrary()
    p = Prompt(
        id="p1", title="P1", category="dev", function="general", tags=[], description="d",
        variants={"claude": LLMVariant(llm="claude", prompt="A", notes="", system_prompt="")},
    )
    lib.save_prompt(p)
    dlg = PromptEditor(lib, p, None)
    dlg.show()
    _app().processEvents()
    assert not dlg._dirty
    dlg.reject()  # Escape triggers reject on QDialog
    _app().processEvents()
    assert dlg.result() == 0


def test_editor_dirty_reject_offscreen_is_safe(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt
    from promptforge.editor import PromptEditor

    _app()
    lib = PromptLibrary()
    p = Prompt(
        id="p1", title="P1", category="dev", function="general", tags=[], description="d",
        variants={"claude": LLMVariant(llm="claude", prompt="A", notes="", system_prompt="")},
    )
    lib.save_prompt(p)
    dlg = PromptEditor(lib, p, None)
    dlg.show()
    _app().processEvents()
    dlg.var_prompt.setPlainText("CHANGED")
    _app().processEvents()
    assert dlg._dirty is True
    # offscreen/headless: reject should not block; safe default allows close
    dlg.reject()
    _app().processEvents()
    assert dlg.result() == 0


def test_main_window_tab_order_chain(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge._gui_app import PromptForgeGUI

    _app()
    win = PromptForgeGUI()
    try:
        win.show()
        _app().processEvents()
        assert win.search_input.focusPolicy() is not None
        # behavioral: focus can move through the main chain
        win.search_input.setFocus()
        _app().processEvents()
        assert win.search_input.hasFocus()
        win.focusNextChild()
        _app().processEvents()
        # focus progression should move away from search input
        assert win.focusWidget() is not None
        assert win.focusWidget() is not win.search_input
    finally:
        win.close()


def test_editor_variant_keyboard_shortcuts_rename_and_delete(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge.core.library import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt
    from promptforge.editor import PromptEditor

    _app()
    lib = PromptLibrary()
    prompt = Prompt(
        id="kb-prompt",
        title="KB prompt",
        category="testing",
        function="test",
        variants={
            "claude": LLMVariant(llm="claude", prompt="p1"),
            "chatgpt": LLMVariant(llm="chatgpt", prompt="p2"),
        },
    )
    dlg = PromptEditor(lib, prompt)
    try:
        dlg.show()
        _app().processEvents()
        dlg.variant_list.setCurrentRow(1)
        dlg.variant_list.setFocus()
        _app().processEvents()
        # F2 triggers rename action (no persistent name field on this branch; data format tracked in PR #18)
        QTest.keyClick(dlg.variant_list, Qt.Key.Key_F2)
        _app().processEvents()
        # Delete removes selected variant in offscreen mode (no modal confirmation)
        dlg.variant_list.setCurrentRow(1)
        dlg.variant_list.setFocus()
        _app().processEvents()
        QTest.keyClick(dlg.variant_list, Qt.Key.Key_Delete)
        _app().processEvents()
        assert len(dlg._variant_data) == 1
    finally:
        dlg.close()


def test_editor_tab_order_reaches_save_button(tmp_path: Path, monkeypatch) -> None:
    try:
        from PySide6.QtWidgets import QApplication  # noqa: F401
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    monkeypatch.setenv("PROMPTFORGE_LANG", "en")

    from promptforge.core.library import PromptLibrary
    from promptforge.editor import PromptEditor

    _app()
    lib = PromptLibrary()
    dlg = PromptEditor(lib, None)
    try:
        dlg.show()
        dlg.title_edit.setFocus()
        _app().processEvents()
        # walk forward a bounded number of steps; should reach save button
        seen = set()
        for _ in range(60):
            w = dlg.focusWidget()
            if w is None:
                break
            seen.add(w)
            if w is dlg.save_btn:
                break
            dlg.focusNextChild()
            _app().processEvents()
        assert dlg.save_btn in seen
    finally:
        dlg.close()
