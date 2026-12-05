"""CLI error-code and safe-failure coverage (isolated synthetic data)."""
from __future__ import annotations

import sys

import pytest

sys.path.insert(0, "src")


def test_cmd_generate_failure_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge import cli
    # invalid level handled; force failure via empty description -> ValueError
    with pytest.raises(SystemExit) as e:
        monkeypatch.setattr(sys, "argv", ["promptforge", "generate", "", "--save"])
        cli.main()
    assert e.value.code == 1


def test_import_missing_file_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge import cli
    with pytest.raises(SystemExit) as e:
        monkeypatch.setattr(sys, "argv", ["promptforge", "import", str(tmp_path / "nope.md")])
        cli.main()
    assert e.value.code == 1


def test_json_import_missing_file_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge import cli
    with pytest.raises(SystemExit) as e:
        monkeypatch.setattr(sys, "argv", ["promptforge", "json-import", str(tmp_path / "nope.json")])
        cli.main()
    assert e.value.code == 1


def test_restore_missing_backup_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge import cli
    with pytest.raises(SystemExit) as e:
        monkeypatch.setattr(sys, "argv", ["promptforge", "restore", str(tmp_path / "nope-backup")])
        cli.main()
    assert e.value.code == 1


def test_invalid_args_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge import cli
    with pytest.raises(SystemExit) as e:
        monkeypatch.setattr(sys, "argv", ["promptforge", "no-such-command"])
        cli.main()
    assert e.value.code != 0


def test_export_invalid_format_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    from promptforge import cli
    with pytest.raises(SystemExit) as e:
        monkeypatch.setattr(sys, "argv", ["promptforge", "export", str(tmp_path / "out"), "--format", "zz"])
        cli.main()
    assert e.value.code != 0
