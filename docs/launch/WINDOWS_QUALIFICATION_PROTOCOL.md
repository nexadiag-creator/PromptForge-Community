# Windows qualification protocol (v0.3.1)

Status: **PHYSICAL QUALIFICATION NOT EXECUTED**. Automated candidate build is possible (see manifest/evidence); it is not a physical qualification.

## Scope
- Build a candidate installer with the reproducible build script (PyInstaller staging + Inno Setup 6).
- Verify install / upgrade / uninstall / user-data preservation on an isolated Windows VM/machine.
- Record SmartScreen, DPI, and keyboard/focus behavior with real evidence.

## Preconditions
- Windows 10/11 test machine or VM (snapshot before scenarios).
- Inno Setup 6 installed (`ISCC.exe`, official source: jrsoftware.org).
- PowerShell 7 (`pwsh`).
- Python 3.11/3.12 with project deps + PyInstaller + PySide6>=6.6 + rich.
- Source: PromptForge Community at a specific commit (record SHA). For v0.3.1 builds, `pyproject`/`__init__` = 0.3.1 and winget manifest must match.
- Official published v0.3.1 release hashes kept for reference (do not confuse with candidate rebuild).

## Build (reproducible, preferred)
From repository root / PowerShell:
```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File V0.03.00/installer/build.ps1 `
  -Version 0.3.1 `
  -ProjectRoot V0.03.00 `
  -Python <python-with-pyinstaller-pyside6-rich> `
  -InnoCompiler "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" `
  -OutRoot <isolated-out-dir>
```
Notes:
- The script validates version against `pyproject.toml` and winget manifest, stages PyInstaller payloads, compiles Inno Setup, emits SHA-256, and checks for private prompt leakage.
- It does **not** publish, tag, sign, or modify repo files.

Low-level reference only (requires an already staged payload; not sufficient alone):
```powershell
iscc /DAppVersion=0.3.1 /DStageDir=<stage> /DOutputDir=<out> V0.03.00/installer/PromptForge.iss
```

## Verify build artifact
- [ ] File exists (`PromptForge-Setup-0.3.1.exe`).
- [ ] SHA256 recorded.
- [ ] AppVersion/metadata corresponds to 0.3.1.
- [ ] Candidate SHA256 recorded separately from published v0.3.1 SHA256.
- [ ] Installer is unsigned (expected) unless signing is explicitly introduced.

## Install (clean profile)
- [ ] Install per-user.
- [ ] SmartScreen behavior recorded (exact text/editor/buttons; do not generalize from one machine).
- [ ] App launches from Start Menu.
- [ ] Version shown is 0.3.1.
- [ ] Create synthetic prompt and confirm local persistence.

## Upgrade
- [ ] Install over existing supported version in same profile.
- [ ] User data preserved (synthetic prompt still present).
- [ ] App still launches.

## Uninstall
- [ ] Uninstall via Windows Settings.
- [ ] App removed.
- [ ] User data preserved or removed according to documented policy (record actual result; do not delete user data to force pass).
- [ ] No unrelated files removed.

## DPI / Accessibility
- [ ] 100%, 125%, 150% checked (real display/session).
- [ ] No clipped controls/text.
- [ ] Keyboard/focus navigation works.

## Evidence to capture
- Source commit SHA, build command, tool versions.
- OS version, build number, architecture, DPI scaling.
- Installer hash (candidate) and published reference hash.
- Screenshots (synthetic data only).
- Pass/fail per step (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`).
- Exact command/output logs.

## Do not claim
- "Validated on Windows" unless steps above were executed and recorded.
- "No SmartScreen warning" globally.
- Candidate rebuild hash == published release hash.
- Any publication/release readiness without qualification + explicit decision.
