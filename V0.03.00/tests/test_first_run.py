"""First-run behaviour: absence of the optional bundled library must be silent.

The local-first distribution ships no private prompts, so `assets/library` is
intentionally absent. This must not emit a user-facing warning on every call.
"""
from __future__ import annotations

import logging
from pathlib import Path

import promptforge.core.library as libmod


def test_find_library_dir_absence_is_debug_not_warning(tmp_path, monkeypatch, caplog):
    monkeypatch.chdir(tmp_path)
    real_is_dir = Path.is_dir

    def fake_is_dir(self: Path) -> bool:
        if self.name == "library" and self.parent.name == "assets":
            return False
        return real_is_dir(self)

    monkeypatch.setattr(Path, "is_dir", fake_is_dir)

    with caplog.at_level(logging.DEBUG, logger="promptforge.core.library"):
        caplog.clear()
        resolved = libmod._find_library_dir()

    assert resolved.name == "library"
    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert warnings == [], f"unexpected warning(s): {[r.getMessage() for r in warnings]}"


def test_empty_user_library_loads_without_warning(tmp_path, monkeypatch, caplog):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    lib = libmod.PromptLibrary()
    with caplog.at_level(logging.WARNING, logger="promptforge.core.library"):
        lib.reload()
    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert warnings == [], f"unexpected warning(s): {[r.getMessage() for r in warnings]}"
    assert lib.total_prompts == 0