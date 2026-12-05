"""Platform-aware paths for PromptForge user data/config/cache.

Core code is separated from user library data. Packaged assets may be read-only;
user-writable data must live in a platform-appropriate directory.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_NAME = "PromptForge"


def _windows_appdata() -> Path:
    base = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base)
    return Path.home() / "AppData" / "Roaming"


def user_data_dir(app_name: str = APP_NAME) -> Path:
    """Return the writable user data directory for PromptForge."""
    override = os.environ.get("PROMPTFORGE_DATA_DIR")
    if override:
        return Path(override).expanduser()
    if sys.platform == "win32":
        return _windows_appdata() / app_name
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / app_name
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".local" / "share"
    return base / app_name.lower()


def user_config_dir(app_name: str = APP_NAME) -> Path:
    """Return the writable user config directory for PromptForge."""
    override = os.environ.get("PROMPTFORGE_CONFIG_DIR")
    if override:
        return Path(override).expanduser()
    if sys.platform == "win32":
        return user_data_dir(app_name)
    if sys.platform == "darwin":
        return user_data_dir(app_name)
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / app_name.lower()


def user_cache_dir(app_name: str = APP_NAME) -> Path:
    """Return the writable cache/temp directory for PromptForge."""
    override = os.environ.get("PROMPTFORGE_CACHE_DIR")
    if override:
        return Path(override).expanduser()
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA")
        base = Path(local) if local else Path.home() / "AppData" / "Local"
        return base / app_name / "Cache"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / app_name
    xdg = os.environ.get("XDG_CACHE_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".cache"
    return base / app_name.lower()


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path
