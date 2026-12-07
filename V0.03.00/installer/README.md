# PromptForge - Installer / Distribution (v0.3.0 pre-release)

## Status (2026-12-07)
- v0.3.0 Windows installer published on the **GitHub pre-release** (not latest/stable): `PromptForge-Setup-0.3.0.exe`.
- Installer is **unsigned** (no code-signing certificate). SmartScreen warning possible.
- SHA-256 (published asset): `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`.
- WinGet manifest PR **open/in validation**: microsoft/winget-pkgs #499099. **Not indexed/available** until merged.
- PyPI: not published.

## Build (reproducible)
- Inno Setup script: `PromptForge.iss` (per-user, silent `/VERYSILENT`, data preserved).
- Build script: `build.ps1` (isolated, outside repo, computes SHA-256, anti-leak checks). Requires Inno Setup (`iscc`) and build deps.
- Never rebuild after publishing a hash.

## Shortcuts / PATH
- GUI Start Menu shortcut is created (`promptforge-gui.exe`).
- The `promptforge` CLI executable is installed but **NOT added to PATH** (by design, known limitation).

## Data safety
- User data (`%APPDATA%\PromptForge` / `PROMPTFORGE_DATA_DIR`) must never be deleted on update/uninstall.
- **AppId is frozen after first publication** (`{{C1A9F2D4-7E3B-4F6A-9C2D-5B8E1A7F3D60}` in ISS => ProductCode `{GUID}_is1`). Never change it (breaks upgrades/ARP/WinGet matching).
