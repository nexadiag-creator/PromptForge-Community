<# 
Windows qualification diagnostic (READ-ONLY)
- Does NOT install/enable Windows features, does NOT modify system config, does NOT launch installer.
- Reports isolation options and qualification prerequisites.

Usage:
  pwsh -NoProfile -ExecutionPolicy Bypass -File V0.03.00/scripts/windows_qualification_diagnostic.ps1 `
    -CandidatePath "C:\path\PromptForge-Setup-0.3.1.exe" `
    -ExpectedSha256 "EDCB9DD69E057554CC51163C03ED79D99608AD60154AC41EB3272F703F6473E9" `
    -OutDir ".\diagnostic-out"
#>
[CmdletBinding()]
param(
  [string]$CandidatePath = "",
  [string]$ExpectedSha256 = "",
  [string]$OutDir = (Join-Path (Get-Location) "pf-qualification-diagnostic")
)

$ErrorActionPreference = "Continue"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

function Add-Result([System.Collections.Generic.List[object]]$list, [string]$name, [string]$status, [string]$detail) {
  $list.Add([pscustomobject]@{ check=$name; status=$status; detail=$detail }) | Out-Null
}

$results = [System.Collections.Generic.List[object]]::new()

# OS / elevation
$os = Get-CimInstance Win32_OperatingSystem -ErrorAction SilentlyContinue
$osText = if ($os) { "$($os.Caption) $($os.Version) build $($os.BuildNumber) $($os.OSArchitecture)" } else { "unavailable" }
Add-Result $results "os" "INFO" $osText

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object Security.Principal.WindowsPrincipal($identity)
$isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
Add-Result $results "elevation" ($(if($isAdmin){"INFO"}else{"WARN"})) ($(if($isAdmin){"elevated"}else{"not elevated (some feature checks may be unavailable)"}))

# Disk space (system drive)
$sysDrive = Get-PSDrive -Name ($env:SystemDrive.TrimEnd(':')) -ErrorAction SilentlyContinue
if ($sysDrive) {
  $freeGb = [math]::Round($sysDrive.Free/1GB,2)
  $status = if ($freeGb -ge 10) { "PASS" } else { "WARN" }
  Add-Result $results "disk_free_gb" $status "$freeGb GB free on $($env:SystemDrive)"
} else {
  Add-Result $results "disk_free_gb" "UNKNOWN" "unable to query system drive"
}

# Virtualization / isolation options (read-only)
$hyperVFeature = $null
try { $hyperVFeature = (Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All -ErrorAction Stop).State } catch { $hyperVFeature = "unavailable: $($_.Exception.Message)" }
Add-Result $results "hyperv_feature" "INFO" "$hyperVFeature"

$hyperVCmd = Get-Command Get-VM -ErrorAction SilentlyContinue
Add-Result $results "hyperv_cmdlets" ($(if($hyperVCmd){"INFO"}else{"INFO"})) ($(if($hyperVCmd){"Get-VM available"}else{"Get-VM not available"}))

$vms = @()
$vmsQueried = $false
if ($hyperVCmd) {
  try { $vms = @(Get-VM -ErrorAction Stop | Select-Object -First 20 Name,State); $vmsQueried = $true } catch { Add-Result $results "hyperv_vms" "WARN" "Get-VM query failed: $($_.Exception.Message)" }
}
if ($hyperVCmd -and $vmsQueried) {
  $detail = if ($vms.Count -eq 0) { "no VMs listed" } else { ($vms | ForEach-Object { "$($_.Name)[$($_.State)]" }) -join ", " }
  Add-Result $results "hyperv_vms" "INFO" $detail
}

$sandbox = Join-Path $env:SystemRoot "System32\WindowsSandbox.exe"
Add-Result $results "windows_sandbox" ($(if(Test-Path $sandbox){"INFO"}else{"INFO"})) ($(if(Test-Path $sandbox){"present ($sandbox)"}else{"not present"}))

$vbox = Get-Command VBoxManage -ErrorAction SilentlyContinue
Add-Result $results "virtualbox" ($(if($vbox){"INFO"}else{"INFO"})) ($(if($vbox){"VBoxManage available"}else{"not found"}))

# Tools
$pwsh = $PSVersionTable.PSVersion.ToString()
Add-Result $results "powershell" "PASS" $pwsh

$iscc = Get-Command iscc -ErrorAction SilentlyContinue
$isccPath = if ($iscc) { $iscc.Source } elseif (Test-Path "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") { "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" } elseif (Test-Path "C:\Program Files (x86)\Inno Setup 6\ISCC.exe") { "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" } else { "" }
Add-Result $results "inno_setup_iscc" ($(if($isccPath){"PASS"}else{"WARN"})) ($(if($isccPath){$isccPath}else{"not found"}))

# Candidate installer
if ($CandidatePath) {
  if (Test-Path $CandidatePath) {
    $item = Get-Item $CandidatePath
    $hash = (Get-FileHash $CandidatePath -Algorithm SHA256).Hash
    $hashStatus = "INFO"
    $hashDetail = "sha256=$hash"
    if ($ExpectedSha256) {
      if ($hash.ToUpperInvariant() -eq $ExpectedSha256.ToUpperInvariant()) { $hashStatus = "PASS"; $hashDetail = "sha256 matches expected ($hash)" }
      else { $hashStatus = "FAIL"; $hashDetail = "sha256 MISMATCH expected=$ExpectedSha256 actual=$hash" }
    }
    Add-Result $results "candidate_present" "PASS" "$($item.FullName) ($($item.Length) bytes)"
    Add-Result $results "candidate_sha256" $hashStatus $hashDetail
  } else {
    Add-Result $results "candidate_present" "FAIL" "not found: $CandidatePath"
  }
} else {
  Add-Result $results "candidate_present" "WARN" "CandidatePath not provided"
}

# Qualification kit presence (optional local check)
$kitFiles = @("QUALIFICATION_RESULTS_TEMPLATE.md","Collect-QualificationEvidence.ps1","RUN_ON_VM.md","QUALIFICATION_MANIFEST.md","SHA256.txt")
$kitDir = Split-Path -Parent $CandidatePath
if ($CandidatePath -and (Test-Path $kitDir)) {
  $missing = @($kitFiles | Where-Object { -not (Test-Path (Join-Path $kitDir $_)) })
  if ($missing.Count -eq 0) { Add-Result $results "qualification_kit" "PASS" "all kit files present in $kitDir" }
  else { Add-Result $results "qualification_kit" "WARN" "missing in ${kitDir}: $($missing -join ', ')" }
}

# Summary / recommendation (non-binding)
$hasVM = ($hyperVCmd -and $vms.Count -gt 0) -or (Test-Path $sandbox) -or [bool]$vbox
$recommendation = if (-not $CandidatePath) {
  "Provide -CandidatePath and -ExpectedSha256. No physical test executed."
} elseif ($results | Where-Object { $_.check -eq 'candidate_sha256' -and $_.status -eq 'FAIL' }) {
  "STOP: candidate SHA256 mismatch. Do not test this file."
} elseif ($hasVM) {
  "Isolation option detected. Use an isolated VM/sandbox and run physical qualification scenarios A-F. No scenario marked PASS by this script."
} else {
  "No confirmed isolated VM/sandbox detected by this read-only check. Prepare/obtain an isolated Windows VM, then run A-F manually with evidence."
}

$report = [pscustomobject]@{
  generated_at = (Get-Date).ToString("s")
  machine = $env:COMPUTERNAME
  user = $env:USERNAME
  os = $osText
  is_admin = $isAdmin
  recommendation = $recommendation
  checks = $results
  physical_qualification_status = "NOT RUN"
}

$jsonPath = Join-Path $OutDir "diagnostic.json"
$mdPath = Join-Path $OutDir "diagnostic.md"
$report | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $jsonPath

$md = @()
$md += "# Windows Qualification Diagnostic"
$md += ""
$md += "- Generated: $($report.generated_at)"
$md += "- Machine: $($report.machine)"
$md += "- OS: $($report.os)"
$md += "- Admin: $($report.is_admin)"
$md += "- Physical qualification status: **NOT RUN**"
$md += ""
$md += "## Recommendation"
$md += ""
$md += $report.recommendation
$md += ""
$md += "## Checks"
$md += ""
$md += "| Check | Status | Detail |"
$md += "|---|---|---|"
foreach ($r in $results) { $md += "| $($r.check) | $($r.status) | $($r.detail.Replace('|','/')) |" }
$md -join "`n" | Set-Content -Encoding UTF8 $mdPath

Write-Host "Diagnostic written: $jsonPath"
Write-Host "Diagnostic written: $mdPath"
Write-Host "Physical qualification status: NOT RUN"
