# UI/Layout technical changelog (dev local)

## 2026-03 (v0.3.0-dev local, uncommitted unless noted)

- 28c6c40: default window 1200x700 (then adjusted) + assisted generator options + compose_description().
- Local post-28c6c40:
  - Window: default 1200x600, min 900x560; geometry restore clamped (no maximized/fullscreen/off-screen/absurd size).
  - Generator: actions (Generate/Save/Auto-suggest) pinned outside scroll; options panel collapsible; vertical-only internal scroll; options labels follow UI language.
  - Generator layout: Level/Category/Function/LLM moved to 2-line grid (no horizontal overflow at 1200x600).
  - UX: composed instruction preview (optional), tooltips on option groups, empty-state guidance, selection preserved on refresh.
  - Structure: extracted _build_header/_build_sidebar/_build_prompt_list_panel/_build_preview_tab/_build_generator_tab; centralized layout constants.
  - Styles: partial centralization helpers (_btn_primary/_secondary, labels/status/empty state).
  - Tests (offscreen, non-visual): geometry clamp, 900x560 smoke, combos fit width, actions visible/not in scroll, assisted options collapsed, refresh preserves selection.
  - Tooling: scripts/verify.ps1; docs/DEV_RUN_WINDOWS.md.
  - Editor: min size 700x500; unsaved-change title marker (`*`).

Validation: ruff + mypy --strict + pytest (offscreen) pass locally; Windows 10 visual human validation still required.
