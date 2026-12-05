"""Pytest fixtures for PromptForge tests.

Ensures tests never mutate packaged library assets by running against a temporary
copy and verifying packaged asset hashes are unchanged at session end.
"""

from __future__ import annotations

import hashlib
import os
import shutil
from pathlib import Path

import pytest

# Environment variables that control where PromptForge reads/writes user data.
# They must never point at the real user library during tests.
_ISOLATED_ENV = (
    "PROMPTFORGE_DATA_DIR",
    "PROMPTFORGE_CONFIG_DIR",
    "PROMPTFORGE_CACHE_DIR",
    "PROMPTFORGE_BACKUP_DIR",
)


@pytest.fixture(scope="session", autouse=True)
def _isolate_user_data(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Force every test to use a disposable data/config/cache/backup root.

    This is a safety net for tests that forget to monkeypatch the environment:
    running the suite must never read or write the real personal library.
    """
    root = tmp_path_factory.mktemp("promptforge-isolated-user-data")
    saved = {key: os.environ.get(key) for key in _ISOLATED_ENV}
    os.environ["PROMPTFORGE_DATA_DIR"] = str(root / "data")
    os.environ["PROMPTFORGE_CONFIG_DIR"] = str(root / "config")
    os.environ["PROMPTFORGE_CACHE_DIR"] = str(root / "cache")
    os.environ["PROMPTFORGE_BACKUP_DIR"] = str(root / "backups")
    try:
        yield root
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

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
