"""Isolated tests for core.paths (no real user dirs touched)."""
from __future__ import annotations

import sys

sys.path.insert(0, "src")


def test_user_data_dir_override(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge.core.paths import user_data_dir
    assert user_data_dir() == tmp_path / "data"


def test_user_config_dir_override(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    from promptforge.core.paths import user_config_dir
    assert user_config_dir() == tmp_path / "cfg"


def test_user_cache_dir_override(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CACHE_DIR", str(tmp_path / "cache"))
    from promptforge.core.paths import user_cache_dir
    assert user_cache_dir() == tmp_path / "cache"


def test_user_data_dir_default_windows(tmp_path, monkeypatch):
    monkeypatch.delenv("PROMPTFORGE_DATA_DIR", raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    import importlib

    import promptforge.core.paths as paths
    importlib.reload(paths)
    if sys.platform == "win32":
        assert paths.user_data_dir() == tmp_path / "roaming" / "PromptForge"


def test_ensure_dir_creates_and_is_idempotent(tmp_path):
    from promptforge.core.paths import ensure_dir
    d = tmp_path / "a" / "b" / "c"
    assert ensure_dir(d) == d and d.is_dir()
    assert ensure_dir(d) == d and d.is_dir()


def test_ensure_dir_existing_dir(tmp_path):
    from promptforge.core.paths import ensure_dir
    d = tmp_path / "x"
    d.mkdir()
    assert ensure_dir(d) == d


def test_app_name_default(tmp_path, monkeypatch):
    monkeypatch.delenv("PROMPTFORGE_DATA_DIR", raising=False)
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    from promptforge.core.paths import user_config_dir, user_data_dir
    # override path always wins regardless of app_name
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "d"))
    assert user_data_dir("X") == tmp_path / "d"
    assert user_config_dir("X") == tmp_path / "cfg"
