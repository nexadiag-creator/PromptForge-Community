"""PromptForge professional design system (centralized tokens).

Safe, additive: does NOT remove or alter existing `theme.py`; existing
stylesheets keep working. Provides a coherent token set + dark/light palettes
+ a base stylesheet so components can share one source of truth. Full visual
rebuild + physical inspection are NOT claimed (see GUI redesign honesty).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

from promptforge import theme as _t
from promptforge.theme import FONT_FAMILY, MONO

# ── spacing / sizing scale ────────────────────────────────────────────────
SPACING = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "xxl": 32}
RADIUS = {"sm": 4, "md": 6, "lg": 10}
FONT_SIZE = {
    "xs": 11, "sm": 12, "md": 13, "lg": 15, "xl": 18, "title": 20,
    # list delegate sizes (kept as tokens so no component hardcodes pt sizes)
    "list_title": 10, "list_subtitle": 8,
}
FONT_FAMILY_UI = FONT_FAMILY
FONT_FAMILY_MONO = MONO
# Qt QFont wants a single family name, not a CSS font stack.
FONT_FAMILY_QT = "Segoe UI"

# keep accessible contrast; not a fabricated guarantee
@dataclass(frozen=True)
class Palette:
    name: str
    dark_bg: str
    darker_bg: str
    surface: str
    border: str
    accent: str
    accent_glow: str
    green: str
    orange: str
    red: str
    text: str
    text_dim: str
    text_muted: str
    heading: str
    selection: str


DARK = Palette(
    name="dark",
    dark_bg=_t.DARK_BG,
    darker_bg=_t.DARKER_BG,
    surface=_t.SURFACE,
    border=_t.BORDER,
    accent=_t.ACCENT,
    accent_glow=_t.ACCENT_GLOW,
    green=_t.GREEN,
    orange=_t.ORANGE,
    red=_t.RED,
    text=_t.TEXT,
    text_dim=_t.TEXT_DIM,
    text_muted=_t.TEXT_MUTED,
    heading=_t.HEADING,
    selection="#1f6feb",
)

LIGHT = Palette(
    name="light",
    dark_bg="#ffffff",
    darker_bg="#f6f8fa",
    surface="#ffffff",
    border="#d0d7de",
    accent="#0969da",
    accent_glow="#0969da22",
    green="#1a7f37",
    orange="#9a6700",
    red="#cf222e",
    text="#1f2328",
    text_dim="#59636e",
    text_muted="#818b98",
    heading="#1f2328",
    selection="#0969da",
)

PALETTES = {"dark": DARK, "light": LIGHT}


def palette(theme: str = "dark") -> Palette:
    """Return a palette; unknown theme safely falls back to dark."""
    return PALETTES.get((theme or "").strip().lower(), DARK)


def base_stylesheet(p: Palette | None = None, theme: str = "dark") -> str:
    """Coherent base Qt stylesheet from tokens (single source of truth).

    Covers every global widget rule (buttons, inputs, lists, group boxes,
    splitters, tabs, menus, scroll bars) so components no longer re-declare
    per-widget stylesheets. Components may still add *component-specific*
    rules, but the shared look comes from here and the selected palette.
    """
    pal = p or palette(theme)
    r = RADIUS["md"]
    return f"""
* {{ font-family: {FONT_FAMILY_UI}; font-size: {FONT_SIZE['md']}px; color: {pal.text}; }}
QMainWindow, QDialog {{ background: {pal.dark_bg}; }}
QWidget {{ background: {pal.dark_bg}; }}
QFrame#panel {{ background: {pal.surface}; border: 1px solid {pal.border}; border-radius: {r}px; }}
QGroupBox {{
    font-size: 10px; font-weight: 700; color: {pal.text_dim};
    border: 1px solid {pal.border}; border-radius: {r}px;
    margin-top: 14px; padding: 16px 12px 8px; letter-spacing: 0.5px;
    text-transform: uppercase;
}}
QGroupBox::title {{
    subcontrol-origin: margin; subcontrol-position: top left;
    padding: 0 8px; background: {pal.dark_bg}; color: {pal.accent};
}}
QSplitter::handle {{ background: {pal.border}; }}
QPushButton {{ background: transparent; color: {pal.text};
    border: 1px solid {pal.border}; border-radius: {r}px;
    padding: 8px 16px; font-weight: 600; }}
QPushButton:hover {{ background: {pal.accent_glow}; border-color: {pal.accent}; color: {pal.accent}; }}
QPushButton:pressed {{ background: {pal.accent}; color: {pal.darker_bg}; }}
QPushButton:disabled {{ color: {pal.text_muted}; border-color: {pal.border}; background: transparent; }}
QLineEdit, QPlainTextEdit, QTextEdit, QComboBox {{ background: {pal.surface};
    border: 1px solid {pal.border}; border-radius: {r}px; padding: 8px 12px;
    color: {pal.text}; selection-background-color: {pal.selection}; }}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus {{ border-color: {pal.accent}; }}
QTextEdit, QPlainTextEdit {{ font-family: {FONT_FAMILY_MONO}; }}
QComboBox:hover {{ border-color: {pal.accent}; }}
QComboBox::drop-down {{ border: none; padding-right: 8px; }}
QComboBox QAbstractItemView {{ background: {pal.surface}; color: {pal.text};
    border: 1px solid {pal.border}; selection-background-color: {pal.accent}; selection-color: {pal.darker_bg}; }}
QListWidget, QTableWidget, QTreeWidget {{ background: {pal.surface};
    border: 1px solid {pal.border}; border-radius: {r}px; outline: none; padding: 2px; }}
QListWidget::item {{ padding: 8px 12px; border-bottom: 1px solid {pal.border}; border-radius: 4px; margin: 0 2px; }}
QListWidget::item:selected {{ background: {pal.accent}; color: {pal.darker_bg}; font-weight: 600; }}
QListWidget::item:hover:!selected {{ background: {pal.accent_glow}; color: {pal.accent}; }}
QMenuBar, QMenu {{ background: {pal.darker_bg}; color: {pal.text}; border: 1px solid {pal.border}; }}
QMenu::item {{ padding: 6px 24px; }}
QMenu::item:selected {{ background: {pal.accent}; color: {pal.darker_bg}; }}
QTabWidget::pane {{ background: {pal.dark_bg}; border: none; }}
QTabBar::tab {{ background: {pal.darker_bg}; color: {pal.text_dim}; border: none;
    padding: 8px 20px; font-size: 11px; font-weight: 600; }}
QTabBar::tab:selected {{ background: {pal.dark_bg}; color: {pal.accent}; border-bottom: 2px solid {pal.accent}; }}
QTabBar::tab:hover:!selected {{ color: {pal.text}; }}
QScrollBar:vertical {{ background: {pal.dark_bg}; width: 8px; border: none; }}
QScrollBar::handle:vertical {{ background: {pal.border}; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {pal.text_dim}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: {pal.dark_bg}; height: 8px; border: none; }}
QScrollBar::handle:horizontal {{ background: {pal.border}; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
*:focus {{ outline: none; }}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus {{ border-color: {pal.accent}; }}
""".strip()


# ── theme preference (env override > persisted > dark) ────────────────────
THEME_ENV = "PROMPTFORGE_THEME"
DEFAULT_THEME = "dark"


def _theme_pref_file() -> Path:
    from promptforge.core.paths import user_config_dir

    base = os.environ.get("PROMPTFORGE_CONFIG_DIR") or str(user_config_dir())
    return Path(base) / "theme.json"


def get_theme() -> str:
    """Effective theme name: `PROMPTFORGE_THEME` env, else persisted, else dark."""
    env = os.environ.get(THEME_ENV)
    if env and env.strip().lower() in PALETTES:
        return env.strip().lower()
    f = _theme_pref_file()
    try:
        if f.is_file():
            data = json.loads(f.read_text(encoding="utf-8"))
            name = str(data.get("theme", "")).lower() if isinstance(data, dict) else ""
            if name in PALETTES:
                return name
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        pass
    return DEFAULT_THEME


def set_theme(theme: str) -> str:
    """Persist a supported theme; unknown -> dark. Returns the effective name.

    The change is applied on next launch (the running Qt stylesheet/palette is
    built once at startup). A best-effort write: never block the app on it.
    """
    name = (theme or "").strip().lower()
    effective = name if name in PALETTES else DEFAULT_THEME
    f = _theme_pref_file()
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f".{f.name}.tmp")
        tmp.write_text(json.dumps({"theme": effective}, indent=2), encoding="utf-8")
        os.replace(tmp, f)
    except OSError:
        pass
    return effective
