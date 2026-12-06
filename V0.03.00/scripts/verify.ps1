param()
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = "$root\src"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:QT_QPA_PLATFORM = "offscreen"
$py = "C:/Users/user/AppData/Local/OpenCodeTools/dev-venv/Scripts/python.exe"
Write-Host "== ruff =="
& $py -m ruff check "$root\src" "$root\tests"
Write-Host "== compileall =="
& $py -m compileall -q "$root\src" "$root\tests"
Write-Host "== mypy =="
& $py -m mypy "$root\src\promptforge" --strict
Write-Host "== pytest (offscreen, non visuel) =="
& $py -m pytest -p no:cacheprovider -q "$root\tests"
Write-Host "== OK =="

