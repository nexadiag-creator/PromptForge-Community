# Evidence index (archived local artifacts)

This folder archives local qualification/launch artifacts recovered from `pf-community-work` (work/community-consolidation) on 2026-12-11.
Purpose: preserve useful evidence and protocols without claiming unexecuted validation.

## Artifacts

| Artifact | Origin | Verification status | Use | Limits |
|---|---|---|---|---|
| `WINDOWS_QUALIFICATION_PROTOCOL.md` | Local protocol draft (2026-12-10), updated 2026-12-11 | Physical qualification NOT EXECUTED; automated candidate build documented separately | Reproducible checklist for Windows install/upgrade/uninstall/data/SmartScreen/DPI | Requires isolated Windows machine/VM; candidate build != published artifact |
| `FIRST_USE.md` | Local draft based on v0.3.1 public assets | Partially verified against published release names/hashes | First-use path (installer/wheel/CLI) | Not a substitute for real Windows qualification |
| `RELEASE_FACTS.md` | Local snapshot from public release metadata (2026-12-10) | Verified against GitHub release/assets at capture time | Traceable release facts/hashes | Snapshot; re-verify before any future release |
| `CAPTURE_CHECKLIST.md` | Local draft | Process checklist only | Real GUI capture rules (synthetic data) | No capture produced by this doc |
| `DEMO_SCRIPT.md` | Local draft | Scripted scenario only | 30s demo flow | Not a recorded demo |
| `WHAT_IT_IS.md` | Local positioning draft | Factual claims to re-verify before publication | Product scope/limits summary | Draft wording; review before public use |
| `V0.03.00/scripts/bench_search.py` | Local benchmark script (2026-12-10) | Executed locally during issue #22 investigation | Reproduce search benchmark | Micro-benchmark; not Windows GUI end-user perf proof |
| `V0.03.00/docs/qa/perf/issue22_bench_2026-12-10.txt` | Local bench output | Real local run (captured) | Evidence for #22 | Single-run context; no perf gain claim |
| `V0.03.00/docs/qa/perf/issue22_bench_2026-12-10_multirun.txt` | Local before/after 3-run output | Real local run (captured) | Evidence for #22 | **No performance gain demonstrated**; small differences/noise; debounce is UX change only |

## Notes

- No secrets, private prompts, or private-repo content included.
- Historical test results must remain attached to their original commit/HEAD.
- Do not treat these artifacts as Windows installer qualification proof.
