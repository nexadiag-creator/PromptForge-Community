# Release facts (verified)

Verified on 2026-12-10 from public GitHub release/assets and local source.

## Version/reference
- Declared app/package version (source): `0.3.1` (`V0.03.00/pyproject.toml`, `V0.03.00/src/promptforge/__init__.py`).
- Inno Setup: `AppVersion` required at build time (`/DAppVersion=<version>`), not hardcoded.
- GitHub latest release: `v0.2.1` (Latest).
- GitHub pre-release: `v0.3.1` (Pre-release), tag `v0.3.1`.

## v0.3.1 assets (GitHub release)
- `promptforge-0.3.1-py3-none-any.whl` (80911 bytes)
- `promptforge-0.3.1.tar.gz` (113232 bytes)
- `PromptForge-Setup-0.3.1.exe` (47194882 bytes)
- `PROMPTFORGE_V031_WINDOWS_REAL_SYNTHETIC_2026-12-09.png` (28225 bytes)
- `SHA256SUMS.txt` (289 bytes)

## v0.3.1 SHA256 (from release SHA256SUMS.txt)
- `9bc376b793f1edda0af80fdf1cbf517467fc4f227358a9b0c01679ef98613630  promptforge-0.3.1-py3-none-any.whl`
- `3db93571bc832a93485e04a391947f5cf7d68f6fac9afba68c8cf8b0f8a565b8  promptforge-0.3.1.tar.gz`
- `3d3991320f785d8e1059e2d109d2c588f90eb16445cb56d3745c725ba5ed518e  PromptForge-Setup-0.3.1.exe`

## Caveats
- Installer is unsigned; SmartScreen may warn.
- Windows real-machine qualification remains limited/partial (see QA docs).
- Local consolidation work is not a published release.
