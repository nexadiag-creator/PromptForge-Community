"""Tests for the centralized design system (no visual claim)."""
from __future__ import annotations

import sys

sys.path.insert(0, "src")


def test_palettes_dark_light_unknown_fallback():
    from promptforge.design import DARK, LIGHT, palette
    assert palette("dark") is DARK
    assert palette("light") is LIGHT
    assert palette("nope") is DARK
    assert palette("") is DARK
    assert DARK.name == "dark" and LIGHT.name == "light"


def test_spacing_radius_font_tokens():
    from promptforge.design import FONT_SIZE, RADIUS, SPACING
    assert SPACING["sm"] == 8 and SPACING["md"] == 12
    assert RADIUS["md"] == 6
    assert FONT_SIZE["md"] == 13


def test_base_stylesheet_contains_tokens_and_focus():
    from promptforge.design import base_stylesheet, palette
    s = base_stylesheet(palette("dark"))
    assert "QPushButton" in s and "QLineEdit" in s and "*:focus" in s
    assert palette("dark").accent in s
    light = base_stylesheet(palette("light"))
    assert palette("light").text in light


def test_theme_py_unchanged_and_importable():
    # additive design system must not break existing theme constants
    import promptforge.theme as theme
    assert theme.DARK_BG and theme.ACCENT and theme.FONT_FAMILY
    assert theme.ACCENT_GLOW_QT == "#3358a6ff"
