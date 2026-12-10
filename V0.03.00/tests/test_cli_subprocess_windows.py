from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def _run(args, tmp_path, input_bytes=None):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
    env["PROMPTFORGE_DATA_DIR"] = str(tmp_path / "data")
    env["PROMPTFORGE_CONFIG_DIR"] = str(tmp_path / "cfg")
    return subprocess.run(
        [sys.executable, "-m", "promptforge", *args],
        input=input_bytes,
        capture_output=True,
        env=env,
        cwd=str(Path(__file__).resolve().parents[1]),
        timeout=30,
    )


def test_show_missing_id_exits_nonzero_subprocess(tmp_path):
    r = _run(["show", "does_not_exist"], tmp_path)
    assert r.returncode != 0
    assert b"Traceback" not in (r.stderr or b"")
    assert b"not found" in (r.stdout or b"").lower() or b"not found" in (r.stderr or b"").lower()


def test_list_runs_and_exits_zero(tmp_path):
    r = _run(["list"], tmp_path)
    assert r.returncode == 0
    assert b"Traceback" not in (r.stderr or b"")


def test_search_runs_and_exits_zero(tmp_path):
    r = _run(["search", "nothing"], tmp_path)
    assert r.returncode == 0
    assert b"Traceback" not in (r.stderr or b"")
