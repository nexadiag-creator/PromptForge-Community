"""Regression tests for CLI category and function filtering."""

from __future__ import annotations

import io
import sys
from argparse import Namespace

from rich.console import Console

from promptforge import cli
from promptforge.core.models import Category, LLMVariant, Prompt


def _prompt(pid: str, category: str, function: str) -> Prompt:
    return Prompt(
        id=pid,
        title=f"Prompt {pid}",
        category=category,
        function=function,
        variants={"claude": LLMVariant(llm="claude", prompt="Synthetic")},
    )


class FakeLibrary:
    def __init__(self):
        self.categories = [
            Category(id="dev", name="Development"),
            Category(id="devops", name="DevOps"),
        ]
        self.total_prompts = 2
        self.library_dir = "."
        self.calls: list[dict] = []

    def filter(self, **kwargs):
        self.calls.append(kwargs)
        prompts = [
            _prompt("a", "dev", "audit"),
            _prompt("b", "devops", "design"),
        ]
        return [
            prompt
            for prompt in prompts
            if not kwargs.get("category") or prompt.category == kwargs["category"]
            if not kwargs.get("function") or prompt.function == kwargs["function"]
        ]


def test_category_resolution_uses_exact_id_or_name_not_partial_match():
    library = FakeLibrary()

    assert cli._resolve_category_ids(library, "devops") == ["devops"]
    assert cli._resolve_category_ids(library, "DevOps") == ["devops"]
    assert cli._resolve_category_ids(library, "custom") == ["custom"]
    assert cli._resolve_category_ids(library, None) is None


def test_cmd_list_applies_function_filter(monkeypatch):
    library = FakeLibrary()
    monkeypatch.setattr(cli, "PromptLibrary", lambda: library)
    monkeypatch.setattr(cli, "console", Console(file=io.StringIO()))

    cli.cmd_list(Namespace(category="devops", function="audit", llm=None))

    assert library.calls == [{"category": "devops", "function": "audit", "llm": None}]


def test_main_exposes_function_filter_for_list_and_export(monkeypatch):
    captured: list[dict] = []
    monkeypatch.setattr(cli, "cmd_list", lambda args: captured.append(vars(args)))
    monkeypatch.setattr(cli, "cmd_export", lambda args: captured.append(vars(args)))

    monkeypatch.setattr(sys, "argv", ["promptforge", "list", "--function", "audit"])
    cli.main()
    monkeypatch.setattr(sys, "argv", ["promptforge", "export", "out", "--function", "design"])
    cli.main()

    assert [args["function"] for args in captured] == ["audit", "design"]
