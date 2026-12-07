# PromptForge - Dev run (Windows 10)

## Point d'entrée
- GUI: `python -m promptforge.gui`
- CLI: `python -m promptforge` / `promptforge`

## Lancer en mode dev (données TEMP isolées, sans toucher %APPDATA%\PromptForge)
```powershell
$env:PROMPTFORGE_DATA_DIR="$env:TEMP\pf-dev\data"
$env:PROMPTFORGE_CONFIG_DIR="$env:TEMP\pf-dev\cfg"
$env:PYTHONPATH="E:\Projects\21_11-DEV_Concurrentiel (PromptForge)\V0.03.00\src"
$env:PYTHONDONTWRITEBYTECODE="1"
Remove-Item Env:\QT_QPA_PLATFORM -ErrorAction SilentlyContinue
python -m promptforge.gui
```

## Vérification locale (automatisée, offscreen = non visuel)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\verify.ps1
```

## Notes
- Les tests GUI offscreen ne remplacent pas une validation visuelle humaine Windows 10.
- Ne jamais utiliser %APPDATA%\PromptForge pour les tests.
