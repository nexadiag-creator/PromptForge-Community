# PromptForge - WinGet manifests (prepared)

## Status
- Manifests (schema 1.9.0, multi-file) target version `0.3.0`.
- Release `v0.3.0` exists as a **GitHub pre-release** (not marked latest). Installer asset is published on that release.
- **NOT submitted** to `microsoft/winget-pkgs`. **NOT indexed** in WinGet until a PR is submitted and merged.
- `InstallerSha256` in `V0.03.00/winget/NexaDiag.PromptForgeCommunity.installer.yaml` must match the SHA-256 of the exact hosted release asset. (Real hash is set via PR; `scripts/check_winget_manifest.py` fails if a placeholder all-zero hash remains.)

## Before any winget-pkgs submission (all mandatory)
1. Confirm target version is qualified as intended (pre-release/stable decision explicit).
2. Ensure installer was built once from the exact target commit (no rebuild after hash is published).
3. Confirm hosted release asset SHA-256 matches manifest `InstallerSha256`.
4. Run `winget validate V0.03.00/winget` (folder must contain only the 3 YAML manifests).
5. Run `python V0.03.00/scripts/check_winget_manifest.py` (must PASS).
6. Qualify on real Windows 10: silent install (/VERYSILENT) as standard user and admin, ARP entry (name/publisher/version), update over previous version with synthetic data preserved, silent uninstall preserves user data, Defender/SmartScreen noted, winget-pkgs SandboxTest.ps1.
7. Submit PR to `microsoft/winget-pkgs` only after explicit approval.

## Alignment
- PackageName/Publisher aligned with Inno Setup `AppName`/`AppPublisher` (`PromptForge Community` / `NexaDiag`) for WinGet upgrade matching.
- Scope: `user`. Installer switches: `/VERYSILENT`, `/SILENT`.

## Do not
- Do not add `winget install ...` to root README until the package is merged/indexed in WinGet.
- Do not submit without real URL + real SHA-256 + qualification evidence.
