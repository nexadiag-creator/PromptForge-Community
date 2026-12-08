# PromptForge - WinGet manifests (v0.3.1 prep)

## Status (2026-12-07)
- Manifests (schema 1.9.0, multi-file) target version `0.3.1` (installer not published yet; SHA256 is placeholder).
- v0.3.1 installer is not published yet. Do not open a winget-pkgs PR until the real installer asset is published and the manifest SHA256 matches it.
- `InstallerSha256` matches the published release asset (`CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`).
- WinGet submission PR: **microsoft/winget-pkgs #499099** (open / in validation). **NOT indexed/available** in WinGet until merged.
- Local test: `winget validate` + `winget install --manifest` PASS (hash verified, ARP matched ProductCode).

## Before merge/indexing
1. WinGet PR validation/maintainer review passes.
2. No claim of "stable" or "signed" (installer is unsigned pre-release).

## Alignment
- PackageName/Publisher aligned with Inno Setup `AppName`/`AppPublisher` (`PromptForge Community` / `NexaDiag`).
- Scope: `user`. Installer switches: `/VERYSILENT`, `/SILENT`.

## Do not
- Do not add `winget install ...` to root README until the package is merged/indexed in WinGet.
