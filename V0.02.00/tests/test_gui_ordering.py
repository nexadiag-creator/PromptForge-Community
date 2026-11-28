from promptforge.core.models import LLMVariant, Prompt
from promptforge.core.presentation import sort_prompts_for_display


def _prompt(prompt_id: str, title: str) -> Prompt:
    return Prompt(
        id=prompt_id,
        title=title,
        category="dev",
        function="general",
        variants={"claude": LLMVariant(llm="claude", prompt="Example")},
    )


def test_visible_prompt_order_keeps_favorites_first_and_matches_selection_order():
    prompts = [
        _prompt("zeta", "Zeta"),
        _prompt("alpha", "Alpha"),
        _prompt("beta", "Beta"),
    ]

    visible = sort_prompts_for_display(prompts, {"zeta"})

    assert [prompt.id for prompt in visible] == ["zeta", "alpha", "beta"]
    assert visible[0] is prompts[0]
