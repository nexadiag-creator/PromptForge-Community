"""Central data-integrity policy for PromptForge v0.3.0.

Simple, testable, no silent data loss. Atomic write is not logical
collision protection; callers must prevalidate and recheck.

The write lock below is a *best-effort advisory* lock between writers that
use this module. It is not a distributed transaction, not a database, and
not a guarantee against external tools editing files directly.
"""
from __future__ import annotations

import json
import os
import shutil
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from promptforge.core.library import PromptValidationError
from promptforge.core.winnames import WINDOWS_RESERVED, is_windows_reserved_name

# Re-export `WINDOWS_RESERVED` for backwards compatibility; single source of truth
# lives in `promptforge.core.winnames`.
__all__ = ["WINDOWS_RESERVED", "is_windows_reserved_name", "validate_portable_slug", "write_lock", "atomic_write_bytes", "atomic_write_text", "atomic_write_json", "backup_file", "WriteResult", "sha256_file"]


def validate_portable_slug(value: str, *, field: str) -> str:
    """POSIX + Windows safe slug. Reuses library slug rules + reserved names."""
    from promptforge.core.library import _validate_slug
    slug = _validate_slug(value, field=field)
    if is_windows_reserved_name(slug):
        raise PromptValidationError(f"{field} is a Windows reserved name: {slug!r}")
    return slug


@contextmanager
def write_lock(path: Path, *, timeout: float = 5.0, stale_after: float = 300.0) -> Iterator[None]:
    """Best-effort advisory inter-process lock for a target path.

    Uses an exclusive ``.<name>.lock`` file next to the target. A lock left
    behind by a crashed writer is reclaimed only when it is older than
    ``stale_after`` seconds. This serializes cooperative writers; it does not
    make fourth-party edits safe and is not claimed as full atomicity.
    """
    path = Path(path)
    lock = path.with_name(f".{path.name}.lock")
    deadline = time.monotonic() + timeout
    fd: int | None = None
    reclaimed = False
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if not reclaimed:
                try:
                    age = time.time() - lock.stat().st_mtime
                except OSError:
                    age = 0.0
                if age > stale_after:
                    try:
                        lock.unlink()
                    except OSError:
                        pass
                    reclaimed = True
                    continue
            if time.monotonic() >= deadline:
                raise PromptValidationError(
                    f"could not acquire write lock (another writer active): {lock}"
                ) from None
            time.sleep(0.05)
    try:
        os.write(fd, str(os.getpid()).encode("ascii", "ignore"))
        os.close(fd)
        fd = None
        yield
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            if lock.exists():
                lock.unlink()
        except OSError:
            pass


def atomic_write_bytes(path: Path, data: bytes, *, overwrite: bool = False) -> None:
    """Write via unique sibling temp + replace under an advisory lock.

    ``overwrite=False`` refuses an existing target. The existence check is
    repeated after staging and immediately before ``os.replace``. No silent
    overwrite, no predictable temp name, no temp residue on failure.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with write_lock(path):
        if path.exists() and not overwrite:
            raise PromptValidationError(f"refusing to overwrite existing file: {path}")
        tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
        try:
            with open(tmp, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            if path.exists() and not overwrite:
                raise PromptValidationError(f"refusing to overwrite existing file: {path}")
            os.replace(tmp, path)
        finally:
            try:
                if tmp.exists():
                    tmp.unlink()
            except OSError:
                pass


def atomic_write_text(path: Path, text: str, *, overwrite: bool = False, encoding: str = "utf-8") -> None:
    atomic_write_bytes(path, text.encode(encoding), overwrite=overwrite)


def atomic_write_json(path: Path, data: Any, *, overwrite: bool = False) -> None:
    atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False), overwrite=overwrite)


def backup_file(path: Path, backup_root: Path) -> Path | None:
    """Copy `path` into backup_root preserving relative name; never overwrite backup."""
    path = Path(path)
    backup_root = Path(backup_root)
    if not path.is_file():
        return None
    backup_root.mkdir(parents=True, exist_ok=True)
    # unique backup name; don't clobber previous backups
    base = path.name
    target = backup_root / base
    n = 1
    while target.exists():
        n += 1
        target = backup_root / f"{path.stem}.{n}{path.suffix}"
    shutil.copy2(path, target)
    return target


@dataclass
class WriteResult:
    ok: bool
    path: Path | None = None
    backup: Path | None = None
    message: str = ""


def sha256_file(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()
