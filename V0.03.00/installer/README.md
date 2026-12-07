# PromptForge - Installer / Distribution (prepared, not qualified for publication)

## Status
- Inno Setup script: `PromptForge.iss` (per-user, silent /VERYSILENT, data preserved).
- Build script: `build.ps1` (isolated, outside repo, computes SHA-256, anti-leak checks).
- **ISCC not available in current environment** -> no real installer built here.
- **Not signed** (no code-signing certificate).
- **Not published / not submitted to WinGet**.

## Requirements before any release
1. Confirm stable target version (not rc).
2. Build once from exact target commit on Windows with Inno Setup (`iscc`) available.
3. Compute SHA-256 of the built installer; never rebuild after publishing hash.
4. Qualify on real Windows 10: silent install (standard user + admin), ARP name/publisher/version, update preserves synthetic test data, silent uninstall preserves user data, Defender/SmartScreen noted.
5. Validate WinGet manifest with real URL + real SHA-256.
6. Only after explicit approval: tag/release/upload/WinGet PR.

## Shortcuts / PATH
- GUI Start Menu shortcut is created (`promptforge-gui.exe`).
- The `promptforge` CLI executable is installed but **NOT added to PATH** (by design). Users can run it from the install directory or add PATH manually.

## Data safety
- User data (%APPDATA%\PromptForge / PROMPTFORGE_DATA_DIR) must never be deleted on update/uninstall.
- **AppId is frozen after first publication** (`{{C1A9F2D4-7E3B-4F6A-9C2D-5B8E1A7F3D60}` in ISS => ProductCode `{GUID}_is1`). Never change it (breaks upgrades/ARP/WinGet matching).
