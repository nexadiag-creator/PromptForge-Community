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


def _pid_is_running(pid: int) -> bool:
    """Best-effort liveness check for a lock owner PID (same host)."""
    if pid <= 0:
        return False
    if os.name == "nt":
        # Windows: os.kill(pid, 0) is unreliable for existence checks.
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            SYNCHRONIZE = 0x00100000
            handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, False, int(pid))
            if handle:
                kernel32.CloseHandle(handle)
                return True
            # Access denied can also mean process exists; fall back conservatively.
            get_last_error = getattr(ctypes, "get_last_error", None)
            err = int(get_last_error()) if callable(get_last_error) else 0
            # ERROR_ACCESS_DENIED = 5 means process exists but we can't query.
            if err == 5:
                return True
            return False
        except Exception:
            return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return True
    return True


def _lock_owner_is_running(lock: Path) -> bool | None:
    """Return True/False when PID is known, None when unknown/unreadable."""
    try:
        raw = lock.read_text(encoding="ascii", errors="ignore").strip()
    except OSError:
        return None
    if not raw:
        return None
    try:
        pid = int(raw)
    except ValueError:
        return None
    return _pid_is_running(pid)


@contextmanager
def write_lock(path: Path, *, timeout: float = 5.0, stale_after: float = 300.0) -> Iterator[None]:
    """Best-effort advisory inter-process lock for a target path.

    Uses an exclusive ``.<name>.lock`` file next to the target. A lock left
    behind by a crashed writer is reclaimed only when it is older than
    ``stale_after`` seconds and the recorded owner PID is not running (or
    unknown). This serializes cooperative writers; it does not make
    fourth-party edits safe and is not claimed as full atomicity.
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
                owner_running = _lock_owner_is_running(lock)
                should_reclaim = age > stale_after and owner_running is not True
                # Also reclaim dead-owner locks even if young (crash recovery).
                if owner_running is False:
                    should_reclaim = True
                if should_reclaim:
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
        pid_bytes = str(os.getpid()).encode("ascii", "ignore")
        os.write(fd, pid_bytes)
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
                # Only remove our own lock (best-effort). Avoid deleting a lock
                # created by another writer after a race/reclaim edge case.
                try:
                    raw = lock.read_text(encoding="ascii", errors="ignore").strip()
                except OSError:
                    raw = ""
                if raw == str(os.getpid()) or not raw:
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
