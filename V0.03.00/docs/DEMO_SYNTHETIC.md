# Synthetic demo (reproducible)

This demo uses **only synthetic data** in an isolated temporary directory. It never reads or writes the user's real PromptForge data.

## Prerequisites
- Python environment with project dependencies installed (including PySide6 for GUI capture).
- Run from repo root.

## Command (Windows PowerShell)
```powershell
$env:PROMPTFORGE_DATA_DIR="$env:TEMP\pf-demo-data"
$env:PROMPTFORGE_CONFIG_DIR="$env:TEMP\pf-demo-cfg"
$env:PROMPTFORGE_BACKUP_DIR="$env:TEMP\pf-demo-bak"
$env:QT_QPA_PLATFORM="offscreen"
python V0.03.00/scripts/demo_synthetic.py --data-dir "$env:TEMP\pf-demo-root" --out "$env:TEMP\pf-demo-shots"
```

## What the script does
1. Creates synthetic prompts (meeting summary, bug triage, welcome email) in an isolated temp data dir.
2. Opens the GUI offscreen and captures screenshots:
   - `01-library.png` (library)
   - `02-preview.png` (preview)
   - `03-search.png` (search/filter)
   - `04-editor.png` (editor)
   - `05-rename.png` (rename action focused)
3. Performs a synthetic **copy** verification (clipboard contains expected demo prompt text).
4. Performs a synthetic **export** verification (`meeting-summary.export.json` created in output dir and contains the prompt id).

## Safety
- No real user prompts/data.
- Uses only `PROMPTFORGE_*` temp dirs.
- Output stays in the selected temp/output folder.

## Notes
- This is an automated offscreen capture, not a Windows physical DPI/reader validation.
