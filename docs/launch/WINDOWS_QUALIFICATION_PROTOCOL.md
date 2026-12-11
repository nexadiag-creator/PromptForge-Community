# Windows qualification protocol (v0.3.1)

Status: NOT EXECUTED in this environment (Inno Setup not found). This is a reproducible protocol.

## Scope
- Build installer with Inno Setup 6.
- Verify install / upgrade / uninstall / user-data preservation.
- Keep tests isolated (VM or clean Windows user profile). Never use personal production profile.

## Preconditions
- Windows 10/11 test machine or VM.
- Inno Setup 6 installed (`iscc.exe`).
- Python 3.11/3.12 + project deps available for build.
- Source: PromptForge Community v0.3.1 (`pyproject`/`__init__` = 0.3.1).
- Official release hashes available for comparison when relevant.

## Build
From `V0.03.00` (or installer working dir as documented):
```powershell
iscc /DAppVersion=0.3.1 /DStageDir=<stage> /DOutputDir=<out> installer\PromptForge.iss
```
Expected output name: `PromptForge-Setup-0.3.1.exe`.

## Verify build artifact
- [ ] File exists.
- [ ] SHA256 recorded.
- [ ] AppVersion/metadata corresponds to 0.3.1.
- [ ] Installer is unsigned (expected) unless signing is explicitly introduced.

## Install (clean profile)
- [ ] Install per-user.
- [ ] SmartScreen behavior recorded (do not generalize from one machine).
- [ ] App launches from Start Menu.
- [ ] Version shown is 0.3.1.
- [ ] Create synthetic prompt and confirm local persistence.

## Upgrade
- [ ] Install over existing v0.3.1 (or prior supported version if planned) in same profile.
- [ ] User data preserved (synthetic prompt still present).
- [ ] App still launches.

## Uninstall
- [ ] Uninstall via Windows Settings.
- [ ] App removed.
- [ ] User data preserved or removed according to documented policy (record actual result).
- [ ] No unrelated files removed.

## Evidence to capture
- OS version, build number, DPI scaling.
- Installer hash.
- Screenshots (synthetic data only).
- Pass/fail per step.
- Exact command/output logs.

## Do not claim
- "Validated on Windows" unless steps above were executed and recorded.
- "No SmartScreen warning" globally.
