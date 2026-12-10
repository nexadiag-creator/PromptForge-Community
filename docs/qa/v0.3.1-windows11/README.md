# QA evidence — PromptForge v0.3.1 (Windows 11)

- **Author:** Mohamed Abdessalem Bal (@mohamed-bal)
- **Date:** 2026-12-10
- **Version tested:** 0.3.1
- **Environment:** Windows 11 Pro 10.0.26300, fr-FR, 150 % DPI, cp1256
- **Context:** Test requested by the maintainer, therefore **not fully independent**.
- **Note:** Performance measurements are the tester's measurements, **not reproduced by the maintainer**.

## Permission

Published with the author's written consent (LinkedIn message, 2026-12-10), under the project's MIT license.

The full PDF report is not included in this repository; only these images are included.

## Screenshots

| File | Caption |
|---|---|
| `screenshots/01_first_run_empty_library_fr.jpg` | First run with an empty library (French UI). |
| `screenshots/02_FIXED_new_category_field_visible_on_empty_library.jpg` | New category field visible on empty library (fixed case shown). |
| `screenshots/03a_variant1_claude_intact_after_switch.jpg` | Variant 1 (Claude) content intact after switching variant. |
| `screenshots/03b_variant2_unsaved_edit_preserved.jpg` | Variant 2 unsaved edit preserved during variant switch. |
| `screenshots/04_FIXED_discard_confirmation_but_english_in_fr.jpg` | Discard confirmation appears, but the dialog is in English in a French UI: see issue #20. |
| `screenshots/05_FIXED_first_manual_prompt_saved.jpg` | First manual prompt saved (fixed case shown). |
| `screenshots/06a_FIXED_search_arabic_existing_word_1_result.jpg` | Arabic search (existing word) returns 1 result (synthetic data). |
| `screenshots/06b_FIXED_search_arabic_nonexistent_word_0_results.jpg` | Arabic search (non-existent word) returns 0 results (synthetic data). |
| `screenshots/06c_FIXED_search_arabic_second_word_1_result.jpg` | Arabic search (second word) returns 1 result (synthetic data). |
| `screenshots/07_language_switch_still_requires_restart.jpg` | Language switch still requires restart (known limitation/defect). |
| `screenshots/08_preview_brackets_literal_mixed_fr_en_buttons.jpg` | Preview shows literal brackets and mixed French/English UI labels/buttons: see issues #19 and #20. |
| `screenshots/09_windows_smartscreen_unsigned_warning_chrome.png` | Microsoft Defender SmartScreen warning when launching the unsigned installer after a Chrome download (Windows 11, Arabic display language). Publisher shown as unknown; "Run anyway" available. Single observation. |

## Charts

| File | Caption |
|---|---|
| `charts/01_bundle_footprint_v0.3.0_vs_v0.3.1.png` | Packaging and footprint, v0.3.0 vs v0.3.1 (tester-measured). Not reproduced by the maintainer. |
| `charts/02_search_latency_and_loader_scan.png` | In-memory search latency / loader scan benchmark by the tester. Not reproduced by the maintainer. See issue #22. |

## Notes

- Screenshots/charts that show known defects are tracked in issues #19 to #22.
- Images are included as provided, without resizing or recompression.
