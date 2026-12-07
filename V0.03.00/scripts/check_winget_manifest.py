#!/usr/bin/env python3
"""Guard: fail if WinGet manifests contain placeholder SHA256 or version/identity mismatches.

Run before any winget-pkgs PR/submission. No CI branching."""
from __future__ import annotations

import re
import sys
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
root = repo / "winget"
if not root.exists():
    print("FAIL: winget folder not found", file=sys.stderr)
    sys.exit(2)
all_files = sorted([p for p in root.iterdir() if p.is_file()])
non_yaml = [p.name for p in all_files if p.suffix.lower() != ".yaml"]
if non_yaml:
    print("FAIL: winget folder must contain only .yaml files; found: " + ", ".join(non_yaml), file=sys.stderr)
    sys.exit(1)
files = sorted(root.glob("*.yaml"))
if not files:
    print("FAIL: no winget yaml files found", file=sys.stderr)
    sys.exit(2)

errors: list[str] = []
for f in files:
    text = f.read_text(encoding="utf-8")

    # Check ALL SHA256 values (finditer)
    for m in re.finditer(r"InstallerSha256:\s*([0-9A-Fa-f]{64})\b", text):
        if m.group(1).lower() == "0" * 64:
            errors.append(f"{f.name}: placeholder all-zero InstallerSha256")

    # Version consistency: InstallerUrl and filename must match PackageVersion
    pv = re.search(r"(?m)^PackageVersion:\s*(\S+)\s*$", text)
    if pv:
        ver = pv.group(1)
        for m in re.finditer(r"(?m)^\s*InstallerUrl:\s*(\S+)\s*$", text):
            url = m.group(1)
            if f"/v{ver}/" not in url:
                errors.append(f"{f.name}: InstallerUrl does not contain /v{ver}/ -> {url}")
            fname = url.rstrip("/").split("/")[-1]
            if ver not in fname:
                errors.append(f"{f.name}: installer filename does not contain version {ver} -> {fname}")

# ProductCode must match "{" + GUID extracted from ISS AppId + "}_is1"
iss = repo / "installer" / "PromptForge.iss"
installer_manifest = root / "NexaDiag.PromptForgeCommunity.installer.yaml"
if iss.exists() and installer_manifest.exists():
    iss_text = iss.read_text(encoding="utf-8")
    m = re.search(r"(?m)^AppId=\{\{([0-9A-Fa-f-]+)\}\s*$", iss_text)
    if not m:
        errors.append("PromptForge.iss: cannot extract AppId GUID (expected AppId={{GUID}} with single closing brace)")
    else:
        expected = "{" + m.group(1) + "}_is1"
        man_text = installer_manifest.read_text(encoding="utf-8")
        pm = re.search(r"(?m)^\s*ProductCode:\s*'?(\{[^}]+\}[^'\s]*)'?\s*$", man_text)
        if not pm:
            errors.append("installer manifest: ProductCode not found")
        elif pm.group(1) != expected:
            errors.append(f"installer manifest: ProductCode {pm.group(1)!r} != expected {expected!r} (from ISS AppId)")

if errors:
    for e in errors:
        print("FAIL: " + e, file=sys.stderr)
    sys.exit(1)

print("PASS: winget manifests OK (" + ", ".join(f.name for f in files) + ")")
