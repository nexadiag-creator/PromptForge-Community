"""Packaging leak-prevention tests.

Builds real archives and inspects their contents. Fails if any private prompt,
internal report, or user-data file leaks into code-only distributions.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

if not os.environ.get("CI"):
    pytest.importorskip("build")
else:
    import importlib.util
    if importlib.util.find_spec("build") is None:
        raise AssertionError("build package is required in CI for packaging/confidentiality leak checks")

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_PROMPT_DIR = "promptforge/assets/library/prompts/"
PRIVATE_FILES = {
    "promptforge/assets/library/categories.json",
    "promptforge/assets/library/geometry.json",
    "promptforge/assets/library/favorites.json",
}
FORBIDDEN_PATTERNS = (
    "typsoft-classifier",
    "remediation/",
    "content_forensics",
    "AUDIT_PROVENANCE",
    "RAPPORT_",
)


def _copy_source(tmp_path: Path) -> Path:
    src = tmp_path / "src"
    ignore = shutil.ignore_patterns(
        "build", "dist", "*.egg-info", ".pytest_cache", ".ruff_cache", "__pycache__", ".venv", "venv"
    )
    shutil.copytree(ROOT, src, ignore=ignore)
    return src


def _build(cmd: list[str], cwd: Path) -> None:
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    assert r.returncode == 0, f"cmd={cmd}\nstdout={r.stdout}\nstderr={r.stderr}"


def _names(path: Path) -> list[str]:
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as z:
            return z.namelist()
    with tarfile.open(path) as t:
        return t.getnames()


def _normalize(names: list[str]) -> list[str]:
    # sdist has top-level promptforge-x.y.z/ prefix
    out = []
    for n in names:
        n = n.replace("\\", "/")
        if n.startswith("promptforge-") and "/" in n:
            n = n.split("/", 1)[1]
        # sdist includes src/ prefix
        if n.startswith("src/"):
            n = n[4:]
        out.append(n)
    return out


def _assert_clean(path: Path) -> None:
    raw = _names(path)
    names = _normalize(raw)
    prompt_json = [n for n in names if "assets/library/prompts/" in n and n.endswith(".json")]
    assert not prompt_json, f"Private prompt JSON leaked in {path.name}: {prompt_json[:5]}"
    for bad in PRIVATE_FILES:
        assert bad not in names, f"Private file leaked in {path.name}: {bad}"
    for n in names:
        low = n.lower()
        for pat in FORBIDDEN_PATTERNS:
            assert pat.lower() not in low, f"Forbidden pattern {pat!r} in {path.name}: {n}"
    # ensure no personal windows path strings in packaged text files
    suspicious = ("c:/users/", "c:\\users\\", "/home/", "\\desktop\\prompts")
    for raw_name in raw:
        n = raw_name.replace("\\", "/")
        if not n.endswith((".py", ".md", ".txt", ".toml", ".cfg", ".json", ".rst")):
            continue
        # The leak-test file itself contains detection patterns as literals.
        if n.endswith("tests/test_packaging_leak.py"):
            continue
        if path.suffix == ".whl":
            with zipfile.ZipFile(path) as z:
                data = z.read(raw_name)
        else:
            with tarfile.open(path) as t:
                f = t.extractfile(raw_name)
                data = f.read() if f else b""
        text = data.decode("utf-8", errors="ignore").lower()
        for s in suspicious:
            assert s not in text, f"Suspicious path string {s!r} in {path.name}:{raw_name}"


@pytest.mark.parametrize("mode", ["direct_wheel", "sdist", "wheel_from_sdist"])
def test_code_only_archive_has_no_private_prompts(tmp_path: Path, mode: str):
    src = _copy_source(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    if mode == "direct_wheel":
        _build([sys.executable, "-m", "build", "--no-isolation", "--wheel", "--outdir", str(out)], src)
        art = next(out.glob("*.whl"))
    elif mode == "sdist":
        _build([sys.executable, "-m", "build", "--no-isolation", "--sdist", "--outdir", str(out)], src)
        art = next(out.glob("*.tar.gz"))
    else:
        _build([sys.executable, "-m", "build", "--no-isolation", "--sdist", "--outdir", str(out)], src)
        sdist = next(out.glob("*.tar.gz"))
        out2 = tmp_path / "out2"
        out2.mkdir()
        _build([sys.executable, "-m", "pip", "wheel", str(sdist), "--no-deps", "--no-build-isolation", "-w", str(out2)], src)
        art = next(out2.glob("*.whl"))
    _assert_clean(art)
