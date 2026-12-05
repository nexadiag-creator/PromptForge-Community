"""Guard against double-encoded (mojibake) source files.

A file is considered mojibake when its text can be re-encoded to CP1252 and
then decoded as UTF-8 into a *different* string: that is the exact signature
of UTF-8 bytes that were misread as CP1252 and saved again as UTF-8 (e.g.
``é`` -> ``Ã©``). Clean ASCII files and files with genuine non-CP1252
characters (⚠, ─, emoji) are not flagged.
"""

from __future__ import annotations

from pathlib import Path

import pytest

SRC_DIR = Path(__file__).resolve().parent.parent / "src" / "promptforge"


def _is_mojibake(text: str) -> bool:
    try:
        fixed = text.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return False
    return fixed != text


def _python_sources() -> list[Path]:
    return sorted(SRC_DIR.rglob("*.py"))


def test_python_sources_are_not_mojibake() -> None:
    offenders: list[str] = []
    for path in _python_sources():
        text = path.read_text(encoding="utf-8")
        if _is_mojibake(text):
            offenders.append(str(path.relative_to(SRC_DIR)))
    assert not offenders, (
        "Double-encoded (mojibake) source files detected; re-save them as UTF-8: "
        + ", ".join(offenders)
    )


@pytest.mark.parametrize("path", _python_sources(), ids=lambda p: p.name)
def test_each_python_source_is_clean_utf8(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert not _is_mojibake(text), f"{path.name} contains mojibake (double-encoded UTF-8)"