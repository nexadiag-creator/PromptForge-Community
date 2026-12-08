#requires -Version 7.0
<#
.SYNOPSIS
    PromptForge v0.3.1 — reproducible Inno Setup installer build.

.DESCRIPTION
    Isolated, reproducible build. Reads version (read-only); does NOT modify
    metadata; does NOT publish, push, merge, tag, or submit WinGet/UniGetUI;
    does NOT change repo files. Builds a standalone PyInstaller payload
    (CLI + GUI, no system Python) and compiles an Inno Setup installer into
    an isolated output directory. Emits SHA-256 of the produced installer.

    This script MIRRORS the Lot-2 construction actually executed. It is not
    a substitute for physical Windows 10/11 qualification (Lot 1) and no
    digital signature is applied.

.NOTES
    Requires Windows + PowerShell 7 + Inno Setup (iscc) + a Python env with
    `promptforge` sources + PyInstaller + PySide6>=6.6 + rich.
    Example:
      ./build.ps1 -Python python -InnoCompiler 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
#>
param(
    [Parameter(Mandatory = $true)][string]$Version,    # REQUIRED; must match winget manifest PackageVersion
    [string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$Python = "python",                         # python with PyInstaller + PySide6 + rich
    [string]$InnoCompiler = "iscc",                     # path to ISCC.exe
    [string]$OutRoot = (Join-Path ([System.IO.Path]::GetTempPath()) "pf-installer-build"),
    [switch]$Gui                                        # also bundle GUI (PySide6>=6.6)
)

$ErrorActionPreference = "Stop"

# -- version resolution: required and must match winget manifest -------------
$pyproject = Join-Path $ProjectRoot "pyproject.toml"
$pyVersion = $null
if (Test-Path $pyproject) {
    $raw = Get-Content $pyproject -Raw
    if ($raw -match '(?m)^version\s*=\s*"([^"]+)"') { $pyVersion = $Matches[1] }
}
$manifest = Join-Path $ProjectRoot "winget\NexaDiag.PromptForgeCommunity.installer.yaml"
if (-not (Test-Path $manifest)) { throw "winget installer manifest not found: $manifest" }
$manifestRaw = Get-Content $manifest -Raw
if ($manifestRaw -match '(?m)^PackageVersion:\s*(.+)$') { $manifestVersion = $Matches[1].Trim() } else { throw "PackageVersion not found in manifest" }
if ($Version -ne $manifestVersion) { throw "AppVersion ($Version) != manifest PackageVersion ($manifestVersion)" }
if ($pyVersion -and $Version -ne $pyVersion) { throw "AppVersion ($Version) != pyproject version ($pyVersion)" }
# warn on placeholder SHA256 (hash is known only after building the real asset; publication guard is check_winget_manifest.py)
if ($manifestRaw -match '(?im)InstallerSha256:\s*0{64}\b') { Write-Warning "Manifest InstallerSha256 is placeholder (all zeros) - replace with real hosted asset hash before any winget PR." }
Write-Host "Version (validated): $Version (pyproject=$pyVersion, manifest=$manifestVersion)" 

# ── resolve Inno compiler ────────────────────────────────────────────────
$iscc = $null
if (Test-Path $InnoCompiler) { $iscc = $InnoCompiler }
elseif (Get-Command $InnoCompiler -ErrorAction SilentlyContinue) { $iscc = (Get-Command $InnoCompiler).Source }
elseif (Test-Path 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe') { $iscc = 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe' }
elseif (Test-Path "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") { $iscc = "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" }
if (-not $iscc) { throw "Inno Setup compiler (iscc) not found. Install Inno Setup 6." }
Write-Host "Inno Setup compiler: $iscc"

# ── isolated build tree (never inside the repo) ───────────────────────────
$src = Join-Path $ProjectRoot "src"
$work = Join-Path $OutRoot "build"
$dist = Join-Path $OutRoot "dist"
$stage = Join-Path $OutRoot "stage"
$out = Join-Path $OutRoot "out"
$entries = Join-Path $OutRoot "entries"
if (Test-Path $OutRoot) { Remove-Item -Recurse -Force $OutRoot }
foreach ($d in @($work, $dist, $stage, $out, $entries)) { New-Item -ItemType Directory -Force -Path $d | Out-Null }

# ── PyInstaller entry scripts (generated in temp, not in repo) ───────────
Set-Content -Encoding UTF8 -Path (Join-Path $entries 'cli_entry.py') -Value "import sys`nfrom promptforge.cli import main`nif __name__ == '__main__':`n    sys.exit(main())`n"
Set-Content -Encoding UTF8 -Path (Join-Path $entries 'gui_entry.py') -Value "from promptforge.gui import main`nif __name__ == '__main__':`n    raise SystemExit(main())`n"

$env:PYTHONDONTWRITEBYTECODE = "1"

# ── build standalone payloads (no system Python at runtime) ──────────────
$workCli = Join-Path $work "work_cli"; $workGui = Join-Path $work "work_gui"
$specCli = Join-Path $work "spec_cli"; $specGui = Join-Path $work "spec_gui"
foreach ($d in @($workCli, $workGui, $specCli, $specGui)) { New-Item -ItemType Directory -Force -Path $d | Out-Null }

& $Python -m PyInstaller --noconfirm --clean --onedir --console --name promptforge `
    --paths $src `
    --exclude-module PySide6 --exclude-module shiboken6 --exclude-module PIL `
    --distpath $dist --workpath $workCli --specpath $specCli `
    (Join-Path $entries 'cli_entry.py')
if ($LASTEXITCODE -ne 0) { throw "PyInstaller CLI build failed" }

& $Python -m PyInstaller --noconfirm --clean --onedir --windowed --name promptforge-gui `
    --paths $src --hidden-import promptforge._gui_app `
    --distpath $dist --workpath $workGui --specpath $specGui `
    (Join-Path $entries 'gui_entry.py')
if ($LASTEXITCODE -ne 0) { throw "PyInstaller GUI build failed" }

# ── stage payload ────────────────────────────────────────────────────────
Copy-Item -Recurse -Force (Join-Path $dist 'promptforge') (Join-Path $stage 'promptforge')
Copy-Item -Recurse -Force (Join-Path $dist 'promptforge-gui') (Join-Path $stage 'promptforge-gui')

# ── compile Inno Setup installer (output isolated; no repo writes) ───────
$iss = Join-Path $PSScriptRoot 'PromptForge.iss'
& $iscc /DAppVersion=$Version /DStageDir="$stage" /DOutputDir="$out" "$iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup compile failed" }

$installer = Join-Path $out "PromptForge-Setup-$Version.exe"
if (-not (Test-Path $installer)) { throw "installer not produced: $installer" }

# ── emit SHA-256 + size (for later WinGet; NOT submitted) ────────────────
$sha = (Get-FileHash $installer -Algorithm SHA256).Hash
$size = (Get-Item $installer).Length
Write-Host "Installer : $installer"
Write-Host "Size      : $size bytes"
Write-Host "SHA-256   : $sha"

# ── verify no private prompts packaged (mirrors CI); read-only ───────────
$leaked = @(Get-ChildItem -Recurse -Path $stage -Filter *.json -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -match 'assets[\\/]library[\\/]prompts' })
if ($leaked.Count -gt 0) { throw "private prompts leaked into package" }
Write-Host "No private prompts in payload."

Write-Host "Build complete. No publication, no version change, no signing."
