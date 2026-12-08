from __future__ import annotations

from pathlib import Path

from rich.console import Console

from promptforge.cli import _render_prompt
from promptforge.core.models import LLMVariant, Prompt


def test_render_prompt_escapes_user_markup(monkeypatch) -> None:
    # User-controlled fields containing Rich markup must not break rendering.
    p = Prompt(
        id="xss-[1]-[/]",
        title="Title [/] [1] [bold]boom[/]",
        category="cat[/]",
        function="fn[1]",
        tags=[],
        description="Desc [/] [1]",
        expected_result="Expect [/] [1]",
        source="Source [/] [1]",
        variants={
            "claude": LLMVariant(
                llm="claude[/]",
                prompt="Hello {{NAME}}",
                notes="n",
                system_prompt="s",
            )
        },
    )

    # Capture output; should not raise MarkupError.
    from promptforge import cli
    buf = Console(record=True, force_terminal=False, width=120)
    monkeypatch.setattr(cli, "console", buf)
    _render_prompt(p, show_source=True)
    out = buf.export_text()
    assert "Title" in out
    assert "boom" in out
    assert "Expect" in out
    assert "Source" in out


def test_find_library_dir_does_not_fallback_to_cwd(tmp_path, monkeypatch) -> None:
    # Even if a library/ exists in cwd, bundled lookup must not use cwd fallback.
    (tmp_path / "library").mkdir()
    (tmp_path / "assets" / "library").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)

    real_is_dir = Path.is_dir

    def fake_is_dir(self: Path) -> bool:
        # Simulate absent bundled package library only.
        if self.name == "library" and self.parent.name == "assets" and "promptforge" in str(self):
            return False
        return real_is_dir(self)

    monkeypatch.setattr(Path, "is_dir", fake_is_dir)
    import promptforge.core.library as libmod
    resolved = libmod._find_library_dir()
    assert resolved != (tmp_path / "library")
    assert resolved != (tmp_path / "assets" / "library")


def test_gui_missing_pyside6_message_mentions_wheel_install(monkeypatch, capsys) -> None:
    import builtins

    import promptforge.gui as gui

    real_import = builtins.__import__

    def fake_import(name, *a, **k):
        if name.startswith('PySide6'):
            raise ImportError('no qt')
        return real_import(name, *a, **k)

    monkeypatch.setattr(builtins, '__import__', fake_import)
    rc = gui.main()
    err = capsys.readouterr().err
    assert rc == 2
    assert 'pip install "PySide6>=6.6"' in err
    assert 'promptforge' in err.lower()


def test_editor_reject_asks_once_no_closeevent_override(tmp_path, monkeypatch) -> None:
    """P1: no closeEvent override; reject() should be the single confirmation path."""
    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    from promptforge import PromptLibrary
    from promptforge.editor import PromptEditor

    # closeEvent should not be overridden on PromptEditor itself (QDialog handles it).
    assert "closeEvent" not in PromptEditor.__dict__

    _ = QApplication.instance() or QApplication([])
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    lib = PromptLibrary()
    dlg = PromptEditor(lib, None, None)
    dlg.title_edit.setText("x")  # makes dirty

    calls = {"n": 0}

    def fake_question(*a, **k):
        calls["n"] += 1
        return QMessageBox.StandardButton.No

    # Force visible + non-offscreen path to exercise confirmation.
    monkeypatch.setattr(dlg, "isVisible", lambda: True)
    monkeypatch.setattr(QMessageBox, "question", fake_question)
    app = QApplication.instance()
    if app is not None:
        monkeypatch.setattr(app, "platformName", lambda: "windows")

    dlg.reject()
    assert calls["n"] == 1


def test_editor_new_prompt_shows_category_input_for_empty_library(tmp_path, monkeypatch) -> None:
    """P0: in an empty library, New Category input must be visible immediately."""
    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
    except Exception:
        import pytest

        pytest.skip("PySide6 not available")

    from promptforge import PromptLibrary
    from promptforge.editor import PromptEditor

    _ = QApplication.instance() or QApplication([])
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    # Prevent accidental blocking dialogs.
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.No)
    lib = PromptLibrary()
    assert lib.categories == []

    dlg = PromptEditor(lib, None, None)
    # Only "New Category..." exists => the input must be visible without user action.
    assert dlg.cat_combo.currentData() == "__new__"
    assert not dlg.new_cat_edit.isHidden()

    dlg.title_edit.setText("My first prompt")
    dlg.new_cat_edit.setText("My Category")
    dlg.var_prompt.setPlainText("Body")
    dlg._save()

    prompts = lib.all_prompts
    assert len(prompts) == 1
    assert prompts[0].category == "my_category"
    dlg.close()


def test_search_preserves_non_latin_and_diacritics(tmp_path, monkeypatch) -> None:
    from promptforge import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    lib = PromptLibrary()
    lib.save_prompt(Prompt(id="fr", title="Café résumé", category="dev", function="general", tags=[], description="",
                           variants={"claude": LLMVariant(llm="claude", prompt="p", notes="")}))
    lib.save_prompt(Prompt(id="ar", title="موجه اختبار", category="dev", function="general", tags=[], description="",
                           variants={"claude": LLMVariant(llm="claude", prompt="p", notes="")}))
    lib.save_prompt(Prompt(id="en", title="Simple", category="dev", function="general", tags=[], description="",
                           variants={"claude": LLMVariant(llm="claude", prompt="p", notes="")}))

    # French accent-insensitive
    assert [p.id for p in lib.filter(search="cafe resume")] == ["fr"]
    # Arabic exact script preserved (must not collapse to empty query)
    assert [p.id for p in lib.filter(search="اختبار")] == ["ar"]
    # Arabic no-match returns empty (must NOT return whole library)
    assert lib.filter(search="غيرموجود") == []
    # Latin no-match
    assert lib.filter(search="zzzz-nope") == []
    # Empty search keeps default behavior (no filter)
    assert len(lib.filter(search="")) == 3


def test_cli_configure_stdio_utf8_reconfigures_non_utf8(monkeypatch) -> None:
    import io
    import sys

    from promptforge import cli

    fake_out = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    fake_err = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", fake_out)
    monkeypatch.setattr(sys, "stderr", fake_err)
    cli._configure_stdio_utf8()
    assert "utf" in (sys.stdout.encoding or "").lower().replace("_", "-")
    assert "utf" in (sys.stderr.encoding or "").lower().replace("_", "-")
    # must not raise on unicode output
    print("ok ✓ café مرحبا", file=sys.stdout)
    sys.stdout.flush()


def test_missing_library_dir_logs_debug_not_error(tmp_path, monkeypatch, caplog) -> None:
    import logging

    from promptforge import PromptLibrary

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    missing = tmp_path / "nope-lib"
    with caplog.at_level(logging.DEBUG, logger="promptforge.core.library"):
        caplog.clear()
        PromptLibrary(missing)
    errors = [r for r in caplog.records if r.levelno >= logging.ERROR and "Library dir does not exist" in r.getMessage()]
    assert errors == []


def test_cmd_list_and_search_escape_user_markup(tmp_path, monkeypatch) -> None:
    """P0: list/search must not raise MarkupError on user-provided markup tokens."""
    from types import SimpleNamespace

    from rich.console import Console

    from promptforge import PromptLibrary, cli
    from promptforge.core.models import LLMVariant, Prompt

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_BACKUP_DIR", str(tmp_path / "bak"))
    lib = PromptLibrary()
    lib.save_prompt(Prompt(
        id="markup", title="[/] [1] [bold]x[/]", category="dev", function="general",
        tags=[], description="d [/] [1]", source="s [/] [1]", expected_result="e [/] [1]",
        variants={"claude": LLMVariant(llm="claude", prompt="body", notes="n [/]")},
    ))

    monkeypatch.setattr(cli, "console", Console(record=True, force_terminal=False, width=120))
    cli.cmd_list(SimpleNamespace(category=None, function=None, llm=None))
    out1 = cli.console.export_text()
    assert "[/] [1] [bold]x[/]" in out1

    monkeypatch.setattr(cli, "console", Console(record=True, force_terminal=False, width=120))
    cli.cmd_search(SimpleNamespace(query="bold"))
    out2 = cli.console.export_text()
    assert "markup" in out2
    assert "No results" not in out2
    assert "[/] [1] [bold]x[/]" in out2
