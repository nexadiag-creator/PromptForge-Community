#!/usr/bin/env python3
"""Guard: fail if WinGet manifests contain placeholder SHA256 or version mismatches.

Run before any winget-pkgs PR/submission. No CI branching."""
from __future__ import annotations

import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "winget"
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

if errors:
    for e in errors:
        print("FAIL: " + e, file=sys.stderr)
    sys.exit(1)

print("PASS: winget manifests OK (" + ", ".join(f.name for f in files) + ")")
