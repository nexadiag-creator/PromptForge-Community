"""Explicit UI state model (incremental extraction)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class UIState:
    """UI state shared by the main window (incremental, non-breaking)."""

    selected_prompt_id: str | None = None
    selected_category: str = "all"
    search_text: str = ""
    selected_tags: list[str] = field(default_factory=list)
    selected_llm_filter: str = ""
    selected_function_filter: str = ""
    load_errors: list[str] = field(default_factory=list)
    dirty_generator: bool = False
