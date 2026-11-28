"""Pytest fixtures for PromptForge tests.

Ensures tests never mutate packaged library assets by running against a temporary
copy and verifying packaged asset hashes are unchanged at session end.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

import pytest

PACKAGED_LIBRARY_DIR = (
    Path(__file__).resolve().parent.parent / "src" / "promptforge" / "assets" / "library"
)


def _hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _snapshot_library(library_dir: Path) -> dict[str, str]:
    if not library_dir.exists():
        return {}
    return {
        str(path.relative_to(library_dir)): _hash_file(path)
        for path in sorted(library_dir.rglob("*"))
        if path.is_file()
    }


_PACKAGED_SNAPSHOT = _snapshot_library(PACKAGED_LIBRARY_DIR)


@pytest.fixture()
def library_dir(tmp_path: Path) -> Path:
    """Provide an isolated copy of the packaged library for each test."""
    dest = tmp_path / "library"
    shutil.copytree(PACKAGED_LIBRARY_DIR, dest)
    return dest


@pytest.fixture(scope="session", autouse=True)
def _assert_packaged_library_unchanged() -> None:
    """Fail the test session if any packaged library asset was mutated."""
    before = dict(_PACKAGED_SNAPSHOT)
    yield
    after = _snapshot_library(PACKAGED_LIBRARY_DIR)
    assert after == before, (
        "Packaged library assets were mutated during tests. "
        f"Before={len(before)} files, After={len(after)} files."
    )
