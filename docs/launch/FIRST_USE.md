# First use (reproducible)

This guide uses synthetic data only.

## Option A - Windows installer (v0.3.1 pre-release)
1. Download `PromptForge-Setup-0.3.1.exe` from the v0.3.1 GitHub pre-release.
2. Verify SHA256:
   ```powershell
   Get-FileHash .\PromptForge-Setup-0.3.1.exe -Algorithm SHA256
   # Expected: 3d3991320f785d8e1059e2d109d2c588f90eb16445cb56d3745c725ba5ed518e
   ```
3. Run installer (unsigned; SmartScreen may warn - verify source/hash first).
4. Launch PromptForge Community from Start Menu.
5. Create prompt: title `Code review checklist`, body `Review {{code}} for bugs and suggest fixes.`
6. Fill `code` with a sample snippet, click Generate, then Copy.

Expected: prompt is stored locally; copy works; no AI call is made by PromptForge.

## Option B - Python GUI (v0.3.1 pre-release wheel)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .\promptforge-0.3.1-py3-none-any.whl
python -m pip install "PySide6>=6.6"
promptforge-gui
```
If launcher not found: `python -m promptforge.gui`.

## Option C - Python CLI (v0.3.1 pre-release wheel)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .\promptforge-0.3.1-py3-none-any.whl
promptforge --help
```

## Notes / limits
- v0.3.1 is a pre-release (not latest/stable on GitHub).
- GUI requires PySide6 in the same environment for v0.3.1 wheel.
- Windows installer does not add `promptforge` CLI to PATH.
- Backup/export data before destructive operations; use JSON for faithful backup.
