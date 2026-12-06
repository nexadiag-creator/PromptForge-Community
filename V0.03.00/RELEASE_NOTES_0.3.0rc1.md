# PromptForge 0.3.0rc1 — Release Notes (candidate, NOT published)

## Status
- Candidate prepared locally for qualification. **No tag / no GitHub Release / no PyPI / no WinGet / no installer publication.**
- Public released version remains **v0.2.1** (`main` and tag `v0.2.1` unchanged).

## Scope
- Local-first prompt library (no LLM provider called, no account, no cloud sync).
- Data-integrity hardening (safe save/rename/import/export, backups, validation).
- Windows 10 GUI/layout fixes (dev-first 3-pane workbench) and assisted generator (optional).

## Safety / compatibility
- Legacy variant keys/LLM fields with uppercase (e.g. `"Claude"`) are normalized to lowercase **on load only**; source JSON file is not modified by loading. Ambiguous post-normalization collisions are rejected explicitly.
- Generator UX: "Clear selections" unchecks assisted checkboxes only; "Reset" resets assisted checkboxes + dropdowns (free text preserved).

## Validation (this candidate, local, synthetic temp data)
- Ruff: PASS
- mypy --strict: PASS (23 source files)
- pytest: 262 passed, 4 skipped, 0 failed
- Coverage: 76.12% (>=70%)
- Build: wheel + sdist PASS; twine check PASS
- Clean venv install/import/CLI/GUI-import(offscreen)/uninstall: PASS
- Migration synthetic (real public v0.2.1 wheel -> 0.3.0rc1 wheel, temp data only): PASS

## Artifacts (local build)
- `promptforge-0.3.0rc1-py3-none-any.whl`
- `promptforge-0.3.0rc1.tar.gz`
- `SHA256SUMS.txt` (see local build output)

## Known limits / NOT PROVEN
- Windows 10 visual validation: reported PASS by user on earlier local build (controlled scope), not revalidated by agent on this exact rc1 artifact.
- Windows 11: OUT OF SCOPE.
- DPI 125%/150%: NOT TESTED.
- Native Windows installer / Authenticode signature: NOT TESTED / NOT PROVEN.
- WinGet: draft manifests only, not qualified.
- Real user-data migration (`%APPDATA%\PromptForge`) not performed (by design).

## Privacy
- No private prompt library included. No `%APPDATA%\PromptForge` data used. Tests used synthetic data in temp dirs.
