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


def test_write_lock_reclaims_dead_pid_even_if_young(tmp_path) -> None:
    import os
    import time

    from promptforge.core.integrity import write_lock

    target = tmp_path / "x.json"
    lock = tmp_path / ".x.json.lock"
    # Dead PID, recent mtime: should be reclaimed.
    lock.write_text("999999999", encoding="ascii")
    os.utime(lock, (time.time(), time.time()))
    with write_lock(target, timeout=0.2, stale_after=300):
        pass
    assert not lock.exists()


def test_write_lock_does_not_reclaim_live_pid_even_if_old(tmp_path) -> None:
    import os
    import time

    import pytest

    from promptforge.core.integrity import write_lock
    from promptforge.core.library import PromptValidationError

    target = tmp_path / "x.json"
    lock = tmp_path / ".x.json.lock"
    # Live PID (current process), old mtime: must NOT be reclaimed.
    lock.write_text(str(os.getpid()), encoding="ascii")
    old = time.time() - 3600
    os.utime(lock, (old, old))
    with pytest.raises(PromptValidationError, match="could not acquire"):
        with write_lock(target, timeout=0.2, stale_after=1):
            pass
    lock.unlink()


def test_write_lock_reclaims_stale_unknown_pid(tmp_path) -> None:
    import os
    import time

    from promptforge.core.integrity import write_lock

    target = tmp_path / "x.json"
    lock = tmp_path / ".x.json.lock"
    lock.write_text("not-a-pid", encoding="ascii")
    old = time.time() - 3600
    os.utime(lock, (old, old))
    with write_lock(target, timeout=0.2, stale_after=1):
        pass
    assert not lock.exists()


def test_write_lock_reclaims_stale_dead_pid(tmp_path) -> None:
    import os
    import time

    from promptforge.core.integrity import write_lock

    target = tmp_path / "x.json"
    lock = tmp_path / ".x.json.lock"
    lock.write_text("999999999", encoding="ascii")
    old = time.time() - 3600
    os.utime(lock, (old, old))
    with write_lock(target, timeout=0.2, stale_after=1):
        pass
    assert not lock.exists()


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
