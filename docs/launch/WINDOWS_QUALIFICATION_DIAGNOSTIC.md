# Windows qualification diagnostic (read-only)

Script: `V0.03.00/scripts/windows_qualification_diagnostic.ps1`

## Purpose
Collect machine/readiness evidence before physical Windows qualification. The script is **read-only**:
- does not enable/install Windows features
- does not modify system configuration
- does not launch the installer
- does not mark any physical scenario PASS

## Run
```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File V0.03.00/scripts/windows_qualification_diagnostic.ps1 `
  -CandidatePath "C:\path\PromptForge-Setup-0.3.1.exe" `
  -ExpectedSha256 "EDCB9DD69E057554CC51163C03ED79D99608AD60154AC41EB3272F703F6473E9" `
  -OutDir ".\diagnostic-out"
```

## Outputs
- `diagnostic.json` (machine-readable)
- `diagnostic.md` (human-readable)

## Interpretation
- `candidate_sha256 = FAIL`: stop; do not test that file.
- `candidate_sha256 = PASS`: candidate matches expected hash (integrity check only).
- `hyperv_feature` / `windows_sandbox` / `virtualbox`: isolation options detected or not.
- `elevation = WARN`: script ran non-elevated; some feature checks may be unavailable.
- `physical_qualification_status` is always `NOT RUN` by this script.

## Human decision still required
- Choose an isolated Windows VM/sandbox/machine.
- Execute qualification scenarios A-F manually with real evidence.
- Record PASS/FAIL/BLOCKED/NOT RUN per scenario in the qualification results template.
