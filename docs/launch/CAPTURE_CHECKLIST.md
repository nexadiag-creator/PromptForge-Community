# Capture checklist (real GUI capture)

## Rules
- Capture only the real running app (no mockup).
- Use synthetic/demo data only.
- Do not show personal files, private prompts, tokens, or unrelated desktop notifications.
- Do not label as "latest stable" unless release status is actually latest.

## Before capture
- [ ] Confirm app version shown is v0.3.1 (or label capture with exact version).
- [ ] Use clean Windows profile/theme or neutral desktop background.
- [ ] Set resolution readable at repo width (e.g. 1280x720 or 1600x900).
- [ ] DPI: capture at 100% first; optionally 125%/150% as separate QA captures.
- [ ] Prepare synthetic prompt data only.

## Capture flow
- [ ] Empty library / first run (optional).
- [ ] New prompt dialog filled with synthetic example.
- [ ] Prompt selected in library.
- [ ] Variable filled and Generate clicked.
- [ ] Copy action visible.

## Output
- [ ] Save PNG screenshot(s) with descriptive names.
- [ ] Save GIF (10-15s) if tool available.
- [ ] Record: date, OS, app version, data = synthetic, capture tool.
- [ ] Store under `docs/screenshots/` or `docs/qa/` with clear naming.

## Not done unless
- [ ] File exists locally.
- [ ] Version/status label is accurate.
- [ ] No private data visible.
