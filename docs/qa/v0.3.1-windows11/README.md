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

## Images

| File | Caption |
|---|---|
| `01-footprint-chart.png` | Packaging and footprint, v0.3.0 vs v0.3.1 (tester-measured). |
| `02-editor-stress-title.png` | New-prompt editor with markup-like and Arabic characters in title and description (synthetic data), v0.3.1. |
| `03-arabic-search-filter.png` | Arabic search query filters the list to the matching prompt (synthetic data). The "Toutes les fonctions" filter is clipped: see issue #20. |
| `04-search-latency-benchmark.png` | In-memory search latency benchmark by the tester. Not reproduced by the maintainer. See issue #22. |
| `05-dirty-cancel-dialog-english.png` | Discard confirmation shown in English in a French UI: see issue #20. |
| `06-variables-and-mixed-language.png` | Variables panel and mixed French/English labels: see issues #19 and #20. |

## Notes

- Screenshots show known defects, tracked in issues #19 to #22.
- Images are included as provided/extracted without resizing or recompression.
