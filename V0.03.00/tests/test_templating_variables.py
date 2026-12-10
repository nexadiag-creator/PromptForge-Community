from __future__ import annotations

from promptforge.core.models import LLMVariant, Prompt
from promptforge.core.templating import extract_variables, render_template, unresolved_variables


def test_extract_variables_supports_spaces_and_dedupes():
    text = "Hello {{name}} {{ name }} {{code}} {{ code }} {{ spaced name }}"
    assert extract_variables(text) == ["code", "name", "spaced name"]


def test_render_template_single_pass_no_reinjection():
    text = "A={{a}} B={{b}}"
    out = render_template(text, {"a": "{{b}}", "b": "INJECTED"})
    assert out == "A={{b}} B=INJECTED"
    assert unresolved_variables(out) == ["b"]


def test_render_template_keeps_unknown_and_empty():
    text = "X={{known}} Y={{unknown}} Z={{empty}}"
    out = render_template(text, {"known": "ok", "empty": ""})
    assert out == "X=ok Y={{unknown}} Z={{empty}}"
    assert unresolved_variables(out) == ["empty", "unknown"]


def test_render_template_preserves_literal_braces_and_multiline():
    text = "JSON: {\"k\":1} {{value}} <{{tag}}>\nline2 {{value}}"
    out = render_template(text, {"value": "A\nB", "tag": "x/y"})
    assert out == "JSON: {\"k\":1} A\nB <x/y>\nline2 A\nB"


def test_detect_and_render_system_prompt_variables():
    prompt = Prompt(
        id="p1",
        title="T",
        category="dev",
        function="audit",
        variants={
            "claude": LLMVariant(
                llm="claude",
                prompt="Review {{ code }}",
                system_prompt="Respond in {{ lang }} for {{ code }}",
            )
        },
    )
    assert prompt.detect_variables("claude") == ["code", "lang"]
    values = {"code": "print('hi')", "lang": "fr"}
    assert render_template(prompt.variants["claude"].prompt, values) == "Review print('hi')"
    assert render_template(prompt.variants["claude"].system_prompt, values) == "Respond in fr for print('hi')"
