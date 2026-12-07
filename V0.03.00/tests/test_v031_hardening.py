from __future__ import annotations

from pathlib import Path

from promptforge.cli import _render_prompt
from promptforge.core.models import LLMVariant, Prompt
from rich.console import Console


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
