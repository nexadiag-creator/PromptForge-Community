#!/usr/bin/env python3
"""Fail if any WinGet manifest contains a placeholder all-zero SHA256.
Run before any winget-pkgs PR/submission."""
from __future__ import annotations
import re, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "winget"
files = sorted(root.glob("*.yaml"))
if not files:
    print("FAIL: no winget yaml files found", file=sys.stderr)
    sys.exit(2)
bad = []
for f in files:
    text = f.read_text(encoding="utf-8")
    m = re.search(r"InstallerSha256:\s*([0-9A-Fa-f]{64})\b", text)
    if m and m.group(1).lower() == "0" * 64:
        bad.append(f.name)
if bad:
    print("FAIL: placeholder all-zero InstallerSha256 found in: " + ", ".join(bad), file=sys.stderr)
    sys.exit(1)
print("PASS: no all-zero InstallerSha256 placeholders in " + ", ".join(f.name for f in files))
