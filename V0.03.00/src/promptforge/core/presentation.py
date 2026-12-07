"""Pure presentation helpers shared by the GUI and tests."""

from __future__ import annotations

from promptforge.core.models import Prompt


def sort_prompts_for_display(prompts: list[Prompt], favorite_ids: set[str]) -> list[Prompt]:
    """Sort favorites first, then titles alphabetically.

    The GUI must use this returned order both to populate the widget and to
    resolve the selected row, preventing display/selection index mismatches.
    """
    return sorted(prompts, key=lambda prompt: (prompt.id not in favorite_ids, prompt.title.lower()))
