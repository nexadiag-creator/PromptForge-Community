"""Release metadata and empty-library readiness checks for the Community edition."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

import promptforge
from promptforge.core.library import PromptLibrary

ROOT = Path(__file__).resolve().parents[1]


def test_package_version_matches_pyproject() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert promptforge.__version__ == data["project"]["version"] == "0.3.0rc1"


def test_empty_user_library_has_no_prompts(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PROMPTFORGE_CACHE_DIR", str(tmp_path / "cache"))
    library = PromptLibrary()
    assert library.total_prompts == 0
    assert library.categories == []


def test_gui_starts_with_empty_library(tmp_path: Path, monkeypatch) -> None:
    pytest.importorskip("PySide6.QtWidgets", reason="GUI extra not installed")
    from PySide6.QtWidgets import QApplication

    from promptforge.gui import PromptForgeGUI

    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PROMPTFORGE_CACHE_DIR", str(tmp_path / "cache"))
    app = QApplication.instance() or QApplication([])
    window = PromptForgeGUI()
    try:
        assert window.library.total_prompts == 0
        assert window.prompt_list.count() == 0
        assert "v0.3.0rc1" in window.windowTitle()
    finally:
        window.close()
        window.deleteLater()
        app.processEvents()
