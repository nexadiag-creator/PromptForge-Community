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
