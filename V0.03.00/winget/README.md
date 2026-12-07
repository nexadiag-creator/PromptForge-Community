# PromptForge - WinGet manifests (prepared, NOT submitted)

## Status
- Prepared manifests (schema 1.9.0, multi-file) for target version 0.3.0 (not qualified as stable until Step 4 PASS). 
- **NOT submitted** to `microsoft/winget-pkgs`. **NOT published/indexed**.
- `InstallerSha256` is a placeholder until a real installer is built from the exact target commit and the hosted asset SHA-256 is verified.

## Required before submission (all mandatory)
1. Confirm stable target version (not rc).
2. Build installer once from the exact target commit (`installer/build.ps1`), outside repo.
3. Host the exact built installer asset on a public GitHub Release (after explicit approval).
4. Compute SHA-256 of the hosted asset and set `InstallerSha256` (never rebuild after publishing hash).
5. Run `winget validate --manifest <folder>` (structural validation currently PASS on template with placeholder hash; real hash required for submission).
6. Qualify on real Windows 10: silent install (/VERYSILENT) as standard user and admin, ARP entry (name/publisher/version), update over previous version with synthetic data preserved, silent uninstall preserves user data, Defender/SmartScreen noted, winget-pkgs SandboxTest.ps1.
7. Submit PR to `microsoft/winget-pkgs` only after explicit approval.

## Alignment
- PackageName/Publisher aligned with Inno Setup `AppName`/`AppPublisher` (`PromptForge Community` / `NexaDiag`) for WinGet upgrade matching.
- Scope: `user`. Installer switches: `/VERYSILENT`, `/SILENT`.

## Do not
- Do not add `winget install ...` to root README until the package is merged/indexed in WinGet.
- Do not submit without real URL + real SHA-256 + qualification evidence.
