from __future__ import annotations

import sys

import pytest

from promptforge import cli
from promptforge.core.library import PromptLibrary
from promptforge.core.models import LLMVariant, Prompt


def _seed(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    lib.save_prompt(Prompt(
        id="p1",
        title="Existing prompt title long enough for table rendering checks",
        category="dev",
        function="audit",
        variants={"claude": LLMVariant(llm="claude", prompt="hello {{name}}")},
    ))
    return lib


def test_show_missing_prompt_exits_nonzero(tmp_path, monkeypatch, capsys):
    _seed(tmp_path, monkeypatch)
    monkeypatch.setattr(sys, "argv", ["promptforge", "show", "does_not_exist"])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 1
    out = capsys.readouterr().out
    assert "not found" in out.lower()


def test_list_renders_at_80_columns(tmp_path, monkeypatch, capsys):
    _seed(tmp_path, monkeypatch)
    # Rich console is module-global; rebuild with narrow width.
    cli.console = cli.Console(width=80, force_terminal=False, color_system=None)
    monkeypatch.setattr(sys, "argv", ["promptforge", "list"])
    cli.main()
    out = capsys.readouterr().out
    assert "Existing prompt title" in out
    # No exception and table should still include key columns/values.
    assert "Variants" in out or "1" in out
