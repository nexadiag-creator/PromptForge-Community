from __future__ import annotations

import os

import pytest

pytest.importorskip("PySide6")
from PySide6.QtWidgets import QApplication  # noqa: E402

from promptforge._gui_app import PromptForgeGUI  # noqa: E402
from promptforge.core.library import PromptLibrary  # noqa: E402
from promptforge.core.models import LLMVariant, Prompt  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def gui(tmp_path, monkeypatch, qapp):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    lib = PromptLibrary()
    for i in range(3):
        lib.save_prompt(Prompt(id=f"p{i}", title=f"Prompt {i}", category="dev", function="audit",
                               variants={"claude": LLMVariant(llm="claude", prompt=f"hello {i}")}))
    w = PromptForgeGUI()
    w.show()
    qapp.processEvents()
    yield w
    w.close()


def test_search_input_is_debounced(gui, qapp):
    calls = {"n": 0}
    orig = gui._refresh

    def counted():
        calls["n"] += 1
        return orig()

    gui._refresh = counted  # type: ignore[assignment]
    gui.search_input.setText("P")
    gui.search_input.setText("Pr")
    gui.search_input.setText("Pro")
    qapp.processEvents()
    # no immediate refresh from keystrokes (debounce pending)
    assert calls["n"] == 0
    # wait for debounce timer
    import time
    t0 = time.time()
    while time.time() - t0 < 1.0 and calls["n"] == 0:
        qapp.processEvents()
        time.sleep(0.02)
    assert calls["n"] == 1
