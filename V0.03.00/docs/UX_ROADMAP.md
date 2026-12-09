# PromptForge UX Roadmap (Lot C)

Status legend: **Done** / **In progress** / **Planned**.  
Scope: community, local-first, no cloud/account/AI dependency. This is a practical dev roadmap (not an audit report).

## Baseline
- `772bdf8` (feature/lot-c-ux, PR #17): variant reorder (up/down, active preserved) + unsaved-variant dirty indicator + FR/EN keys + reorder regression test.
- Earlier Lot C commits on PR #17 (`207cc0a`, `b46ac09`, `92c6d7e`): preview system/prompt/notes sections, per-section copy + copy-all, empty-library actionable state, variant feedback, unsaved-change guard (Save/Discard/Cancel, offscreen-safe).
- `1070906`: explicit tab-order setup (main/editor), focus restore after delete, localized delete status, behavioral tab-focus test.
- This cycle: PR #16 merged (docs/winget hash) into main; feature/lot-c-ux rebased/aligned with main (coordination).

## Done (automated tests exist; manual Windows qualification still needed)
- Preview shows System prompt / Prompt / Notes sections (read-only) and copy actions.
- Empty library state gives a clear next action; actions disabled when no selection.
- Variant reorder up/down with active selection preserved.
- Unsaved variant-change guard (interactive confirmation; headless safe path).
- Basic FR/EN labels for new Lot C controls.

## In progress
- Variant UX safety/polish (clear active state, dirty state, no silent overwrite) — partially covered.
- Variant rename/display name: **partially done** (P1/P2). `name` field persisted (save/native roundtrip, backward-compatible default), editor rename action + name+LLM label, case-insensitive duplicate-name validation (editor). Remaining: richer rename dialog/inline UX polish, model-level policy decision if needed.

## Planned / remaining (next, by user impact)
1. **Variant rename (remaining polish)** — partial
   - Keep conservative `name` field (implemented) compatible with existing data.
   - Improve rename affordance/feedback consistency and edge-case tests as needed.
2. **Accessibility pass (high)** — partial
   - Tab order/focus return, accessible names/tooltips, Esc behavior checks, keyboard variant navigation, destructive-action confirmations.
   - Done so far: some main-control accessible names, focus restore after editor close, rename focus action.
3. **FR/EN completion (high)** — partial
   - Audit remaining hardcoded tooltips/dialog/status strings; centralize in `i18n.py`; add missing-key regression tests.
   - Done so far: header tooltip hardcoded strings localized.
4. **DPI/layout robustness (medium/high)** — not started
   - Fix min sizes/scroll/stretch in main window, editor, preview, dialogs at 100/125/150%.
   - Automated layout checks possible; **Windows physical DPI certification remains manual/NOT TESTED**.
5. **Editor ergonomics (medium)** — partial
   - Clearer save/cancel affordances, visible saved/unsaved state, validation messages.
6. **Synthetic demo (P7)** — partial
   - Reproducible script added: `V0.03.00/scripts/demo_synthetic.py` (isolated temp data, synthetic only).
   - Remaining: fuller capture flow (export/copy), optional GIF, docs.
7. **WinGet 0.3.1 prep (P8)** — blocked/coordination
   - Real SHA256 known for v0.3.1 installer; PR #16 branch has hash-updated manifest. `feature/lot-c-ux` manifest still placeholder (avoid conflicting edit). No external PR/submission.

## Validation notes
- Automated: `compileall`, `ruff`, targeted pytest, full pytest (currently 275 passed, 4 skipped on local run; re-run after changes).
- Manual (required before claiming): real Windows 10/11 interactive GUI, DPI 100/125/150%, keyboard-only flow, SmartScreen/download behavior.
