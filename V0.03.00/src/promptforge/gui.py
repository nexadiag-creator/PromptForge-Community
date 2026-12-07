#!/usr/bin/env python3
"""PromptForge GUI launcher.

PySide6 is an optional dependency. Importing this module never imports Qt: the
actual GUI implementation lives in :mod:`promptforge._gui_app` and is loaded
lazily by :func:`main` or when ``PromptForgeGUI`` is accessed. This keeps the
CLI installable and usable without the ~150 MB Qt runtime.

When PySide6 is missing (or its DLLs cannot be loaded), the launcher prints an
explicit remediation message and exits with status 2 instead of raising an
opaque traceback.
"""

from __future__ import annotations

import sys
from typing import Any

_MISSING_PYSIDE6 = (
    "PromptForge GUI requires PySide6, which is not installed or cannot be loaded.\n"
    "Install it with (wheel/installer Python environment):\n"
    '    python -m pip install \"PySide6>=6.6\"\n'
    "Or install the full package extra from a source checkout:\n"
    '    python -m pip install -e \".[gui]\"\n'
    "The command-line interface does not need PySide6: promptforge --help"
)


def _load_gui_app() -> Any:
    """Import the Qt GUI implementation, translating missing Qt into a clear error."""
    try:
        import PySide6.QtCore  # noqa: F401
        import PySide6.QtWidgets  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(_MISSING_PYSIDE6) from exc

    from promptforge import _gui_app

    return _gui_app


def __getattr__(name: str) -> Any:
    """Lazily expose ``PromptForgeGUI`` so tests and integrations can import it."""
    if name == "PromptForgeGUI":
        return _load_gui_app().PromptForgeGUI
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def main() -> int:
    try:
        gui = _load_gui_app()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    gui.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
