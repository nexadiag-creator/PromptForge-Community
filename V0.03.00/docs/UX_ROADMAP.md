# PromptForge UX Roadmap (Lot C)

Status legend: **Done** / **In progress** / **Planned**.  
Scope: community, local-first, no cloud/account/AI dependency. This is a practical dev roadmap (not an audit report).

## Baseline
- `772bdf8` (feature/lot-c-ux, PR #17): variant reorder (up/down, active preserved) + unsaved-variant dirty indicator + FR/EN keys + reorder regression test.
- Earlier Lot C commits on PR #17 (`207cc0a`, `b46ac09`, `92c6d7e`): preview system/prompt/notes sections, per-section copy + copy-all, empty-library actionable state, variant feedback, unsaved-change guard (Save/Discard/Cancel, offscreen-safe).

## Done (automated tests exist; manual Windows qualification still needed)
- Preview shows System prompt / Prompt / Notes sections (read-only) and copy actions.
- Empty library state gives a clear next action; actions disabled when no selection.
- Variant reorder up/down with active selection preserved.
- Unsaved variant-change guard (interactive confirmation; headless safe path).
- Basic FR/EN labels for new Lot C controls.

## In progress
- Variant UX safety/polish (clear active state, dirty state, no silent overwrite) — partially covered.

## Planned (next, by user impact)
1. **Variant rename (high impact, needs schema decision)**
   - Model currently identifies variants by LLM key (no separate display name). 
   - Conservative option: add optional `name` field with backward-compatible default/migration; validate empty/duplicate; preserve existing data.
   - Do not repurpose LLM field as name.
2. **Accessibility pass (high)**
   - Tab order/focus return, accessible names/tooltips, Esc behavior checks, keyboard variant navigation, destructive-action confirmations.
3. **FR/EN completion (high)**
   - Audit remaining hardcoded tooltips/dialog/status strings; centralize in `i18n.py`; add missing-key regression tests.
4. **DPI/layout robustness (medium/high)**
   - Fix min sizes/scroll/stretch in main window, editor, preview, dialogs at 100/125/150%.
   - Automated layout checks possible; **Windows physical DPI certification remains manual/NOT TESTED**.
5. **Editor ergonomics (medium)**
   - Clearer save/cancel affordances, visible saved/unsaved state, validation messages.

## Validation notes
- Automated: `compileall`, `ruff`, targeted pytest, full pytest (currently 275 passed, 4 skipped on local run; re-run after changes).
- Manual (required before claiming): real Windows 10/11 interactive GUI, DPI 100/125/150%, keyboard-only flow, SmartScreen/download behavior.
