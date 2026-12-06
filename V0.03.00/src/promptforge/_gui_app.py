#!/usr/bin/env python3
"""PromptForge - Professional Prompt Engineering Toolkit."""

from __future__ import annotations

import copy
import html
import json
import logging
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import QFileSystemWatcher, Qt, QTimer, QUrl
from PySide6.QtGui import (
    QColor,
    QDesktopServices,
    QFont,
    QKeySequence,
    QPalette,
    QShortcut,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from promptforge import PromptLibrary, __version__
from promptforge.core.models import LLM_CHOICES, LLMVariant, Prompt
from promptforge.core.paths import ensure_dir, user_data_dir
from promptforge.core.presentation import sort_prompts_for_display
from promptforge.design import base_stylesheet, get_theme, set_theme
from promptforge.design import palette as design_palette
from promptforge.editor import PromptEditor
from promptforge.generator import (
    AUDIENCE_CHOICES,
    CONSTRAINT_CHOICES,
    DETAIL_CHOICES,
    FORMAT_CHOICES,
    LEVELS,
    TASK_CHOICES,
    GeneratorOptions,
    compose_description,
    generate,
    suggest,
)
from promptforge.i18n import get_language, t
from promptforge.ui_layout import (
    CENTER_MIN_W,
    SIDEBAR_MAX_W,
    SIDEBAR_MIN_W,
    WIN_DEFAULT_H,
    WIN_DEFAULT_W,
    WIN_MIN_H,
    WIN_MIN_W,
)
from promptforge.ui_widgets import PromptItemDelegate

logger = logging.getLogger(__name__)



def _badge(text: str, color: str = design_palette().accent) -> str:
    # Qt rich text: escape untrusted text; validate color to avoid style injection.
    safe_text = html.escape(str(text))
    safe_color = re.sub(r"[^#a-zA-Z0-9(),.% ]+", "", str(color))
    return f"<span style='color:{safe_color}; font-size:10px; font-weight:600; background:{safe_color}22; padding:2px 6px; border-radius:3px;'>{safe_text}</span>"


def _open_path_in_file_manager(path: Path)-> None:
    """Reveal a file in the platform file manager without assuming Explorer."""
    if sys.platform == "win32":
        try:
            subprocess.run(["explorer", "/select,", str(path)], check=False)
            return
        except FileNotFoundError:
            pass
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))


# ── Main Window ─────────────────────────────────────────────

class PromptForgeGUI(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"PromptForge v{__version__}")
        self.resize(WIN_DEFAULT_W, WIN_DEFAULT_H)
        self._pal = design_palette(get_theme())

        self.library = PromptLibrary()
        # Never hide corrupted / ambiguous prompt files: surface them in the
        # status bar (non-blocking) and in the logs.
        self._load_errors = self.library.get_load_errors()
        for _err in self._load_errors:
            logger.error("Library load error: %s", _err)
        self.current_prompts: list[Prompt] = []
        from promptforge.ui_state import UIState
        self.ui_state = UIState(load_errors=list(self._load_errors))
        self.current_prompt: Prompt | None = None
        self.current_llm: str = ""
        self.current_preview_llm: str = ""
        self.var_inputs: dict[str, QWidget] = {}
        self._saved_var_values: dict[str, str] = {}
        self._var_values_by_prompt: dict[str, dict[str, str]] = {}
        # Watcher/timer are created in _setup_watcher(); declare them up front so
        # the type checker knows their types and the hasattr() guards stay valid.
        self._watcher: QFileSystemWatcher | None = None
        self._debounce_timer: QTimer | None = None

        data_dir = ensure_dir(user_data_dir())
        self.favs_file = data_dir / "favorites.json"
        self.geo_file = data_dir / "geometry.json"
        self._migrate_legacy_user_files()
        self.favorites: set[str] = self._load_favorites()

        self._item_delegate = PromptItemDelegate(self._pal)

        self._build_ui()
        self._restore_geometry()
        self._build_shortcuts()
        self._setup_tab_order()
        self._setup_watcher()
        self._refresh()
        if self._load_errors:
            self.statusBar().showMessage(
                f"⚠ {len(self._load_errors)} prompt file(s) could not be loaded — "
                "see logs or run `promptforge validate`"
            )
        self._maybe_show_onboarding()

    def _maybe_show_onboarding(self) -> None:
        """Light, non-intrusive onboarding for a first-run empty library."""
        if self.library.total_prompts != 0 or self._load_errors:
            return
        msg = (
            t("onboarding.empty") + " " +
            t("data.location").format(path=self.library.library_dir)
        )
        self.statusBar().showMessage(msg, 12000)

    def _btn_primary(self, btn: QPushButton, color: str | None = None) -> None:
        bg = color or self._pal.accent
        btn.setStyleSheet(f"background:{bg}; color:{self._pal.darker_bg}; font-weight:700; border:none; border-radius:4px; padding:6px 12px; font-size:11px;")

    def _btn_secondary(self, btn: QPushButton) -> None:
        btn.setStyleSheet(f"background:transparent; color:{self._pal.text}; border:1px solid {self._pal.border}; border-radius:4px; padding:6px 10px; font-size:11px;")

    def _style_section_label(self, lbl: QLabel) -> None:
        lbl.setStyleSheet(f"color:{self._pal.text_muted}; font-size:10px; font-weight:700; letter-spacing:1px;")

    def _style_meta_label(self, lbl: QLabel) -> None:
        lbl.setStyleSheet(f"color:{self._pal.text_muted}; font-size:11px; padding-bottom:2px;")

    def _style_title_label(self, lbl: QLabel) -> None:
        lbl.setStyleSheet(f"color:{self._pal.text}; font-size:14px; font-weight:700;")

    def _style_status_bar(self, error: bool = False) -> None:
        color = self._pal.red if error else self._pal.text_dim
        self.statusBar().setStyleSheet(f"background:{self._pal.darker_bg}; border-top:1px solid {self._pal.border}; color:{color}; font-size:11px; padding:2px 12px;")

    def _style_empty_state(self, lbl: QLabel) -> None:
        lbl.setStyleSheet(f"color:{self._pal.text_muted}; background:{self._pal.surface}; border:1px dashed {self._pal.border}; border-radius:8px; padding:18px; font-size:12px;")

    def _build_header(self) -> QFrame:
        header = QFrame()
        header.setObjectName("commandBar")
        header.setFixedHeight(52)
        header.setStyleSheet(
            f"QFrame#commandBar{{background:{self._pal.darker_bg}; border-bottom:1px solid {self._pal.border};}}"
        )
        hl = QHBoxLayout(header)
        hl.setContentsMargins(12, 6, 12, 6)
        hl.setSpacing(8)

        title = QLabel("◆ PromptForge")
        title.setStyleSheet(f"color:{self._pal.accent}; font-size:15px; font-weight:800; padding-right:6px;")
        hl.addWidget(title)
        ver = QLabel(f"v{__version__}")
        ver.setStyleSheet(f"color:{self._pal.text_muted}; font-size:10px; padding-top:4px;")
        hl.addWidget(ver)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(t("search.placeholder") + "  (Ctrl+K)")
        self.search_input.textChanged.connect(self._refresh)
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumWidth(120)
        self.search_input.setMaximumWidth(420)
        hl.addWidget(self.search_input, stretch=1)

        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText(t("tags.placeholder"))
        self.tags_input.textChanged.connect(self._refresh)
        self.tags_input.setClearButtonEnabled(True)
        self.tags_input.setMinimumWidth(80)
        self.tags_input.setMaximumWidth(160)
        hl.addWidget(self.tags_input)

        self.llm_filter = QComboBox()
        self.llm_filter.addItem(t("filter.all_llms"), "")
        for llm in LLM_CHOICES:
            self.llm_filter.addItem(llm.capitalize(), llm)
        self.llm_filter.currentIndexChanged.connect(self._refresh)
        self.llm_filter.setMinimumWidth(90)
        self.llm_filter.setMaximumWidth(130)
        hl.addWidget(self.llm_filter)

        self.fn_filter = QComboBox()
        self.fn_filter.addItem(t("filter.all_functions"), "")
        self.fn_filter.currentIndexChanged.connect(self._refresh)
        self.fn_filter.setMinimumWidth(90)
        self.fn_filter.setMaximumWidth(140)
        hl.addWidget(self.fn_filter)

        hl.addStretch()

        new_btn = QPushButton(t("header.new_prompt"))
        new_btn.setToolTip("Create a new prompt (Ctrl+N)")
        new_btn.clicked.connect(self._new_prompt)
        self._btn_primary(new_btn, self._pal.green)
        hl.addWidget(new_btn)

        data_btn = QPushButton(t("header.data"))
        data_btn.setToolTip("Import, backup, restore, validate")
        data_menu = QMenu(self)
        data_menu.addAction(t("menu.import"), self._import_gui)
        data_menu.addAction(t("menu.backup"), self._backup_gui)
        data_menu.addAction(t("menu.restore"), self._restore_gui)
        data_menu.addAction(t("menu.add_example"), self._add_example_gui)
        data_menu.addSeparator()
        data_menu.addAction(t("menu.validate"), self._validate_gui)
        data_menu.addSeparator()
        data_menu.addAction(t("preview.bulk_export"), self._bulk_export)
        data_btn.setMenu(data_menu)
        hl.addWidget(data_btn)

        about_btn = QPushButton("?")
        about_btn.setFixedWidth(28)
        self._btn_secondary(about_btn)
        about_btn.setStyleSheet(about_btn.styleSheet() + "font-weight:700; font-size:12px;")
        about_btn.clicked.connect(self._show_about)
        hl.addWidget(about_btn)

        # ── Preferences menu (theme / language) ──
        prefs_menu = self.menuBar().addMenu(t("menu.preferences"))
        theme_menu = prefs_menu.addMenu(t("prefs.theme"))
        theme_menu.addAction(t("prefs.theme.dark"), lambda: self._set_theme("dark"))
        theme_menu.addAction(t("prefs.theme.light"), lambda: self._set_theme("light"))
        lang_menu = prefs_menu.addMenu(t("prefs.language"))
        lang_menu.addAction("Français", lambda: self._set_language("fr"))
        lang_menu.addAction("English", lambda: self._set_language("en"))

        view_menu = self.menuBar().addMenu("Affichage" if get_language() == 'fr' else "View")
        view_menu.addAction("1200 x 600 (référence)" if get_language() == 'fr' else "1200 x 600 (reference)", lambda: self._apply_window_size(1200, 600))
        view_menu.addAction("1366 x 768 (confort)" if get_language() == 'fr' else "1366 x 768 (comfort)", lambda: self._apply_window_size(1366, 768))
        view_menu.addAction("900 x 560 (compact)", lambda: self._apply_window_size(900, 560))

        return header

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = self._build_header()

        # ── Main content ──
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        content_layout.addWidget(header)

        body = QSplitter(Qt.Orientation.Horizontal)
        body.setHandleWidth(6)
        body.setChildrenCollapsible(False)
        body.setStyleSheet(f"""
            QSplitter::handle {{
                background: {self._pal.border}; width: 6px; margin: 0 1px;
                border-radius: 2px;
            }}
            QSplitter::handle:hover {{
                background: {self._pal.accent};
            }}
        """)

        self._build_sidebar(body)

        self._build_prompt_list_panel(body)

        # ── RIGHT: Preview & Generator tabs ──
        right = QWidget()
        right.setMinimumWidth(0)
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        self.right_tabs = QTabWidget()
        self.right_tabs.setStyleSheet(f"""
            QTabWidget::pane {{ background:{self._pal.dark_bg}; border: none; }}
            QTabBar::tab {{
                background:{self._pal.darker_bg}; color:{self._pal.text_dim}; border: none;
                padding: 8px 20px; font-size: 11px; font-weight: 600;
            }}
            QTabBar::tab:selected {{ background:{self._pal.dark_bg}; color:{self._pal.accent}; border-bottom: 2px solid {self._pal.accent}; }}
            QTabBar::tab:hover:!selected {{ color:{self._pal.text}; }}
        """)

        self._build_preview_tab()

        self._build_generator_tab(rl)
        rl.addWidget(self.right_tabs)
        body.addWidget(right)
        body.setSizes([230, 280, 690])
        content_layout.addWidget(body, stretch=1)

        root.addWidget(content)

        # Sensible default/minimum window size (Win10 1366x768 friendly). 1200x600 reference.
        self.setMinimumSize(900, 560)
        self.resize(1200, 600)

        sb = self.statusBar()
        self._style_status_bar(False)
        sb.showMessage(t("status.ready"))

    # ── Data ──────────────────────────────────────────────────

    # ── Favorites ─────────────────────────────────────────────

    def _migrate_legacy_user_files(self) -> None:
        """Non-destructive migration from legacy library_dir user files."""
        legacy_dir = self.library.library_dir
        for name in ("favorites.json", "geometry.json"):
            src = legacy_dir / name
            dst = self.favs_file.parent / name
            try:
                if src.is_file() and not dst.exists():
                    # v0.3.0: no silent overwrite; write only if destination absent.
                    from promptforge.core.integrity import atomic_write_text
                    atomic_write_text(dst, src.read_text(encoding="utf-8"), overwrite=False)
            except Exception as exc:
                logger.warning("Failed to migrate legacy %s: %s", name, exc)

    def _load_favorites(self)-> set[str]:
        self._favorites_load_failed = False
        if self.favs_file.is_file():
            try:
                data = json.loads(self.favs_file.read_text(encoding="utf-8"))
                if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
                    raise ValueError("favorites.json must be a list of strings")
                return set(data)
            except Exception as exc:
                self._favorites_load_failed = True
                logger.error("Failed to load favorites; refusing silent rewrite: %s", exc)
        return set()

    def _save_favorites(self) -> None:
        # v0.3.0: don't silently rewrite a corrupt favorites file; atomic + backup.
        if getattr(self, "_favorites_load_failed", False):
            raise RuntimeError("favorites.json could not be read; refusing to overwrite it silently")
        from promptforge.core.integrity import atomic_write_text, backup_file
        backup_root = self.favs_file.parent / "backups"
        if self.favs_file.is_file():
            backup_file(self.favs_file, backup_root)
        atomic_write_text(
            self.favs_file,
            json.dumps(sorted(self.favorites), indent=2),
            overwrite=True,
        )

    def _toggle_favorite(self, pid: str) -> None:
        if pid in self.favorites:
            self.favorites.discard(pid)
        else:
            self.favorites.add(pid)
        self._save_favorites()
        self._stash_current_var_values()
        self._populate_prompt_list()
        for row in range(self.prompt_list.count()):
            item = self.prompt_list.item(row)
            if item and item.data(Qt.ItemDataRole.UserRole) == pid:
                self.prompt_list.setCurrentRow(row)
                break

    def _toggle_current_fav(self) -> None:
        if self.current_prompt:
            self._toggle_favorite(self.current_prompt.id)

    # ── Geometry Persistence ──────────────────────────────────

    def _restore_geometry(self) -> None:
        if self.geo_file.is_file():
            try:
                data = json.loads(self.geo_file.read_text(encoding="utf-8"))
                if "geometry" in data:
                    self.restoreGeometry(bytes(data["geometry"]))
                if "state" in data:
                    self.restoreState(bytes(data["state"]))
            except Exception as exc:
                logger.warning("Failed to restore geometry: %s", exc)
        # Safety: never start maximized/off-screen/tiny; keep reference usable size.
        screen = self.screen()
        avail = screen.availableGeometry() if screen else None
        if self.isMaximized() or self.isFullScreen():
            self.showNormal()
        if avail is not None:
            max_w = max(WIN_MIN_W, avail.width() - 40)
            max_h = max(WIN_MIN_H, avail.height() - 40)
            if self.width() > max_w or self.height() > max_h or self.width() < 980 or self.height() < 620:
                self.resize(min(1200, max_w), min(600, max_h))
            # ensure visible position
            pos = self.pos()
            if pos.x() < avail.left() - 50 or pos.y() < avail.top() - 50 or pos.x() > avail.right() - 100 or pos.y() > avail.bottom() - 100:
                self.move(avail.left() + 20, avail.top() + 20)
        else:
            if self.width() < WIN_MIN_W or self.height() < WIN_MIN_H:
                self.resize(WIN_DEFAULT_W, WIN_DEFAULT_H)

    def _apply_window_size(self, width: int, height: int) -> None:
        screen = self.screen().availableGeometry() if self.screen() else None
        if screen is not None:
            width = min(width, max(WIN_MIN_W, screen.width() - 40))
            height = min(height, max(WIN_MIN_H, screen.height() - 40))
        self.showNormal()
        self.resize(max(WIN_MIN_W, width), max(WIN_MIN_H, height))
        self._save_geometry()

    def _save_geometry(self) -> None:
        try:
            qba = self.saveGeometry()
            qbs = self.saveState()
            from promptforge.core.integrity import atomic_write_text, backup_file
            if self.geo_file.is_file():
                backup_file(self.geo_file, self.geo_file.parent / "backups")
            atomic_write_text(
                self.geo_file,
                json.dumps({
                    "geometry": list(qba.data()),
                    "state": list(qbs.data()),
                }, indent=2),
                overwrite=True,
            )
        except Exception as exc:
            logger.warning("Failed to save geometry: %s", exc)

    def closeEvent(self, event: Any) -> None:
        self._save_geometry()
        super().closeEvent(event)

    def _setup_tab_order(self) -> None:
        # Logical keyboard order: search -> filters -> sidebar -> list -> detail actions
        try:
            self.setTabOrder(self.search_input, self.tags_input)
            self.setTabOrder(self.tags_input, self.llm_filter)
            self.setTabOrder(self.llm_filter, self.fn_filter)
            self.setTabOrder(self.fn_filter, self.category_list)
            self.setTabOrder(self.category_list, self.prompt_list)
            self.setTabOrder(self.prompt_list, self.preview)
        except Exception:
            pass

    def _build_shortcuts(self) -> None:
        # dev-first: keyboard-first navigation; reuse existing handlers (no new mechanics)
        QShortcut(QKeySequence("Ctrl+N"), self, self._new_prompt)
        QShortcut(QKeySequence("Ctrl+E"), self, self._edit_prompt)
        QShortcut(QKeySequence("Delete"), self, self._delete_prompt_keyboard)
        QShortcut(QKeySequence("Ctrl+K"), self, self._focus_search)
        QShortcut(QKeySequence("Ctrl+F"), self, self._focus_search)
        QShortcut(QKeySequence("Ctrl+L"), self, self._focus_search)
        QShortcut(QKeySequence("Ctrl+D"), self, self._duplicate_prompt)
        QShortcut(QKeySequence("Ctrl+R"), self, self._refresh_after_change)
        # tranche 3: keyboard navigation between regions + clearable search
        QShortcut(QKeySequence("Ctrl+1"), self, self._focus_categories)
        QShortcut(QKeySequence("Ctrl+2"), self, self._focus_list)
        QShortcut(QKeySequence("Ctrl+3"), self, self._focus_detail)
        QShortcut(QKeySequence("Ctrl+Shift+K"), self, self._clear_search)

    def _focus_search(self) -> None:
        if hasattr(self, "search_input"):
            self.search_input.setFocus()
            self.search_input.selectAll()

    def _clear_search(self) -> None:
        if hasattr(self, "search_input"):
            self.search_input.setText("")  # clears search -> _refresh restores full list

    def _focus_categories(self) -> None:
        # dev-first: focus the visible sidebar list; keep cat_combo as canonical selector.
        if hasattr(self, "category_list"):
            self.category_list.setFocus()
            if self.category_list.count() and self.category_list.currentRow() < 0:
                self.category_list.setCurrentRow(0)
        elif hasattr(self, "cat_combo"):
            self.cat_combo.setFocus()

    def _on_category_combo_changed(self, _index: int) -> None:
        # Sync sidebar list selection without feedback loops.
        if hasattr(self, "category_list"):
            row = self.cat_combo.currentIndex()
            if row >= 0 and self.category_list.currentRow() != row:
                self.category_list.blockSignals(True)
                self.category_list.setCurrentRow(row)
                self.category_list.blockSignals(False)
        self._refresh()

    def _on_category_list_changed(self, row: int) -> None:
        if row < 0:
            return
        if hasattr(self, "cat_combo") and self.cat_combo.currentIndex() != row:
            self.cat_combo.blockSignals(True)
            self.cat_combo.setCurrentIndex(row)
            self.cat_combo.blockSignals(False)
        self._refresh()

    def _focus_list(self) -> None:
        if hasattr(self, "prompt_list"):
            self.prompt_list.setFocus()
            if self.prompt_list.count() and self.prompt_list.currentRow() < 0:
                self.prompt_list.setCurrentRow(0)

    def _focus_detail(self) -> None:
        if hasattr(self, "preview"):
            self.preview.setFocus()

    def _delete_prompt_keyboard(self) -> None:
        """`Delete` shortcut: never hijack text deletion inside editable widgets."""
        from PySide6.QtWidgets import QApplication, QLineEdit, QPlainTextEdit, QTextEdit
        focus = QApplication.focusWidget()
        if isinstance(focus, (QLineEdit, QTextEdit, QPlainTextEdit)):
            return  # let the focused field handle Delete (edit text), not delete a prompt
        self._delete_prompt()

    # ── File System Watcher ──────────────────────────────────

    def _setup_watcher(self) -> None:
        prompts_dir = self.library.prompts_dir
        if not prompts_dir.is_dir():
            return
        # Clean up previous watcher to avoid leaking watched paths
        if hasattr(self, '_watcher') and self._watcher:
            self._watcher.deleteLater()
        if hasattr(self, '_debounce_timer') and self._debounce_timer:
            self._debounce_timer.stop()
            self._debounce_timer.deleteLater()
        self._watcher = QFileSystemWatcher(self)
        # Watch the prompts directory and all category subdirs
        self._watcher.addPath(str(prompts_dir))
        for cat_dir in prompts_dir.iterdir():
            if cat_dir.is_dir():
                self._watcher.addPath(str(cat_dir))
                # Watch each JSON file in the category for content changes
                for f in cat_dir.iterdir():
                    if f.suffix == ".json":
                        self._watcher.addPath(str(f))
        self._watcher.directoryChanged.connect(self._on_lib_changed)
        self._watcher.fileChanged.connect(self._on_lib_changed)
        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(300)
        self._debounce_timer.timeout.connect(self._on_lib_refresh)

    def _on_lib_changed(self, path: Any) -> None:
        if self._debounce_timer is not None:
            self._debounce_timer.start()

    def _on_lib_refresh(self) -> None:
        self.library.reload()
        self._refresh()
        self._setup_watcher()

    # ── Prompt Management ────────────────────────────────────

    def _refresh_after_change(self) -> None:
        """Reload the view and (re)install the watcher for fresh libraries."""
        self._refresh()
        self._setup_watcher()

    def _show_error(self, title: str, exc: Exception) -> None:
        logger.warning("%s: %s", title, exc)
        QMessageBox.warning(self, title, str(exc))

    def _new_prompt(self) -> None:
        dlg = PromptEditor(self.library, None, self)
        dlg.exec()
        self._refresh_after_change()

    def _edit_prompt(self, pid: str | None = None) -> None:
        pid = pid or (self.current_prompt.id if self.current_prompt else None)
        if not pid:
            return
        p = self.library.get_prompt(pid)
        if not p:
            return
        dlg = PromptEditor(self.library, p, self)
        dlg.exec()
        self._refresh_after_change()

    def _delete_prompt(self, pid: str | None = None) -> None:
        pid = pid or (self.current_prompt.id if self.current_prompt else None)
        if not pid:
            return
        p = self.library.get_prompt(pid)
        if not p:
            return
        ret = QMessageBox.question(
            self, t("delete.title"),
            t("delete.body").format(title=p.title),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ret == QMessageBox.StandardButton.Yes:
            try:
                self.library.delete_prompt(pid)
            except Exception as exc:
                self._show_error(t("delete.error.title"), exc)
                return
            self._refresh_after_change()
            self.statusBar().showMessage(f"Deleted {pid}", 4000)

    def _duplicate_prompt(self, pid: str | None = None) -> None:
        pid = pid or (self.current_prompt.id if self.current_prompt else None)
        if not pid:
            return
        p = self.library.get_prompt(pid)
        if not p:
            return
        new_p = copy.deepcopy(p)
        base = f"{p.id}_copy"
        candidate = base
        n = 2
        while self.library.get_prompt(candidate) is not None:
            candidate = f"{base}{n}"
            n += 1
        new_p.id = candidate
        new_p.title = f"{p.title} (Copy)"
        try:
            self.library.save_prompt(new_p, overwrite=False)
        except Exception as exc:
            self._show_error(t("duplicate.error.title"), exc)
            return
        self._refresh_after_change()
        self.statusBar().showMessage(f"Duplicated → {candidate}", 4000)

    def _prompt_context_menu(self, pos: Any) -> None:
        item = self.prompt_list.itemAt(pos)
        if not item:
            return
        pid = item.data(Qt.ItemDataRole.UserRole)
        if not pid:
            return
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{ background:{self._pal.surface}; color:{self._pal.text}; border:1px solid {self._pal.border}; border-radius:4px; padding:4px; }}
            QMenu::item {{ padding:6px 24px; border-radius:3px; }}
            QMenu::item:selected {{ background:{self._pal.accent}; color:{self._pal.darker_bg}; }}
        """)
        edit_action = menu.addAction(t("menu.edit"))
        dup_action = menu.addAction(t("menu.duplicate"))
        del_action = menu.addAction(t("menu.delete"))
        fav_action = menu.addAction(t("menu.toggle_favorite"))
        menu.addSeparator()
        open_folder_action = menu.addAction(t("menu.open_folder"))
        action = menu.exec(self.prompt_list.mapToGlobal(pos))
        if action == open_folder_action:
            self._open_containing_folder(pid)
        elif action == edit_action:
            self._edit_prompt(pid)
        elif action == dup_action:
            self._duplicate_prompt(pid)
        elif action == del_action:
            self._delete_prompt(pid)
        elif action == fav_action:
            self._toggle_favorite(pid)

    def _open_containing_folder(self, pid: str | None = None) -> None:
        pid = pid or (self.current_prompt.id if self.current_prompt else None)
        if not pid:
            return
        p = self.library.get_prompt(pid)
        if not p:
            return
        try:
            base = self.library.prompts_dir.resolve()
            path = (base / p.category / f"{p.id}.json").resolve()
            path.relative_to(base)
        except Exception:
            QMessageBox.warning(self, t("open_folder.error.title"), t("open_folder.unsafe"))
            return
        if path.is_file():
            _open_path_in_file_manager(path.resolve())

    def _show_about(self) -> None:
        QMessageBox.about(
            self, "About PromptForge",
            f"<h3>PromptForge v{__version__}</h3>"
            "<p>Local-first prompt library with data-integrity safeguards</p>"
            "<p>Browse, filter, edit, and generate AI prompts "
            "by category, function, and LLM.</p>"
            "<hr>"
            f"<p><b>PySide6</b> GUI with dark theme, "
            f"in-app editor, favorites, export.</p>"
            f"<p><b>promptforge</b> CLI with rich output.</p>"
            f"<p>Library: JSON-based, version-controllable.</p>"
        )

    def _bulk_export(self) -> None:
        prompts = self.current_prompts
        if not prompts:
            QMessageBox.information(self, t("export.nothing.title"), t("export.nothing.body"))
            return
        path = QFileDialog.getExistingDirectory(self, t("export.dir_title"))
        if not path:
            return
        try:
            count = self.library.export_prompts(prompts, Path(path))
        except Exception as exc:
            self._show_error(t("export.error.title"), exc)
            return
        QMessageBox.information(
            self, t("export.done.title"),
            t("export.done.body").format(count=count, path=path)
        )

    def _export_prompt(self) -> None:
        p = self.current_prompt
        if not p:
            return
        variant = p.variants.get(self.current_preview_llm) or p.best_variant(self.current_llm or None)
        if not variant:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, t("export.save_title"), f"{p.id}_{variant.llm}.md",
            "Markdown (*.md);;Text (*.txt);;All (*)"
        )
        if not path:
            return
        try:
            # v0.3.0: no silent overwrite; atomic write; shared round-trippable rendering.
            target = Path(path)
            if target.exists():
                raise RuntimeError(f"refusing to overwrite existing export: {target}")
            from promptforge.core.integrity import atomic_write_text
            from promptforge.core.library import render_prompt_markdown
            atomic_write_text(target, render_prompt_markdown(p, variant), overwrite=False)
            self.export_btn.setText(t("export.done_short"))
            QTimer.singleShot(1500, lambda: self.export_btn.setText(t("preview.export")))
        except Exception as e:
            QMessageBox.warning(self, t("export.error.title"), str(e))

    # ── Data (Phase G): GUI import / backup / restore / validate ──

    def _import_gui(self) -> None:
        """Import a Markdown or native-JSON file, reusing the safe core (no silent loss)."""
        from promptforge.core.library import PromptValidationError
        path, _ = QFileDialog.getOpenFileName(
            self, t("import.title"), "", "PromptForge (*.md *.json);;Markdown (*.md);;JSON natif (*.json);;Tous (*)"
        )
        if not path:
            return
        src = Path(path)
        try:
            imported: list[str] = []
            if src.suffix.lower() == ".json":
                text = src.read_text(encoding="utf-8")
                try:
                    kind = json.loads(text).get("kind", "")
                except Exception:
                    kind = ""
                if kind == "promptforge-native-json-bundle":
                    ps, _favs = self.library.import_native_json_bundle(src)
                    imported = [p.title for p in ps]
                else:
                    p, _favs = self.library.import_native_json(src)
                    imported = [p.title]
            else:
                p = self.library.import_markdown(src)
                imported = [p.title]
            self._refresh_after_change()
            details = t("import.done").format(count=len(imported), items="\n".join(imported[:10]))
            QMessageBox.information(
                self, t("import.title"), details + "\n" + t("import.collision_note")
            )
        except (PromptValidationError, OSError, UnicodeDecodeError, ValueError) as e:
            QMessageBox.warning(self, t("import.error.title"), t("import.refused").format(error=e))
        except Exception as e:  # noqa: BLE001 - boundary, surfaced to user
            QMessageBox.warning(self, t("import.error.title"), t("import.refused").format(error=e))

    def _backup_gui(self) -> None:
        """Create a safe backup in a user-chosen directory (SHA-256 + favorites)."""

        from promptforge.core.library import PromptValidationError
        dest = QFileDialog.getExistingDirectory(self, t("backup.dir_title"))
        if not dest:
            return
        label, ok = self._ask_text(t("backup.title"), t("backup.name_label"), "library")
        if not ok:
            return
        # Temporarily point backups at the user-chosen destination, then restore
        # the previous value so a GUI backup never leaks into later operations.
        previous_backup_dir = os.environ.get("PROMPTFORGE_BACKUP_DIR")
        os.environ["PROMPTFORGE_BACKUP_DIR"] = dest
        try:
            backup_dir = self.library.backup_library(label=(label.strip() or "library"))
            QMessageBox.information(self, t("backup.done.title"), t("backup.done").format(path=backup_dir))
        except (PromptValidationError, OSError) as e:
            QMessageBox.warning(self, t("backup.error.title"), str(e))
        except Exception as e:  # noqa: BLE001 - boundary
            QMessageBox.warning(self, t("backup.error.title"), str(e))
        finally:
            if previous_backup_dir is None:
                os.environ.pop("PROMPTFORGE_BACKUP_DIR", None)
            else:
                os.environ["PROMPTFORGE_BACKUP_DIR"] = previous_backup_dir

    def _restore_gui(self) -> None:
        """Restore a backup after explicit confirmation; reuse safe restore_library."""
        from promptforge.core.library import PromptValidationError
        backup_dir, _ = QFileDialog.getOpenFileName(self, t("restore.pick_title"), "", "Manifeste (*.json);;Tous (*)")
        if not backup_dir:
            return
        backup = Path(backup_dir).parent  # restore from backup root (containing manifest/prompts)
        # choose a NEW target that does not exist
        target_parent = QFileDialog.getExistingDirectory(self, t("restore.dir_title"))
        if not target_parent:
            return
        restore_into = Path(target_parent) / f"{backup.name}_restaure"
        ret = QMessageBox.question(
            self, t("restore.confirm.title"),
            t("restore.confirm.body").format(backup=backup, target=restore_into),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ret != QMessageBox.StandardButton.Yes:
            return
        try:
            out = self.library.restore_library(backup, restore_into=restore_into)
            QMessageBox.information(self, t("restore.done.title"), t("restore.done").format(path=out))
        except (PromptValidationError, OSError) as e:
            QMessageBox.warning(self, t("restore.error.title"), t("restore.failed").format(error=e))
        except Exception as e:  # noqa: BLE001 - boundary
            QMessageBox.warning(self, t("restore.error.title"), t("restore.failed").format(error=e))

    def _validate_gui(self) -> None:
        """Validate the library; report results, never silently hide corruption."""
        try:
            self.library.reload()
            errors = self.library.get_load_errors()
        except Exception as e:  # noqa: BLE001 - boundary
            QMessageBox.warning(self, t("validate.title"), t("validate.failed").format(error=e))
            return
        if errors:
            body = t("validate.error_body").format(count=len(errors), errors="\n".join(errors[:20]))
            if len(errors) > 20:
                body += t("validate.more")
            QMessageBox.warning(self, t("validate.error_title"), body)
        else:
            QMessageBox.information(
                self, t("validate.title"),
                t("validate.ok_body").format(count=self.library.total_prompts)
            )

    def _add_example_gui(self) -> None:
        """Add ONE original, clearly-labelled, removable example (user-accepted; no private data)."""
        from promptforge.core.library import PromptValidationError
        example = Prompt(
            id="exemple_promptforge",
            title=t("example.name"),
            category="meta",
            function="generate",
            description=t("example.description"),
            context="",
            source="PromptForge original example",
            tags=["exemple"],
            expected_result=t("example.expected"),
            variables=["SUJET"],
            variants={"claude": LLMVariant(
                llm="claude",
                prompt=t("example.prompt"),
                notes=t("example.notes"),
                system_prompt="",
            )},
        )
        try:
            self.library.save_prompt(example, overwrite=False)
            self._refresh_after_change()
            QMessageBox.information(self, t("example.added.title"), t("example.added.body"))
        except (PromptValidationError, OSError) as e:
            QMessageBox.warning(self, t("example.error.title"), t("example.error_body").format(error=e))
        except Exception as e:  # noqa: BLE001 - boundary
            QMessageBox.warning(self, t("example.error.title"), t("example.error").format(error=e))

    def _ask_text(self, title: str, label: str, default: str = "") -> tuple[str, bool]:
        """Minimal Qt input dialog returning (text, ok)."""
        from PySide6.QtWidgets import QInputDialog
        return QInputDialog.getText(self, title, label, text=default)

    def _set_theme(self, name: str) -> None:
        """Persist the theme preference; applied on next launch."""
        set_theme(name)
        QMessageBox.information(self, t("prefs.title"), t("prefs.restart"))

    def _set_language(self, lang: str) -> None:
        """Persist the language preference; applied on next launch."""
        from promptforge.i18n import set_language

        set_language(lang)
        QMessageBox.information(self, t("prefs.title"), t("prefs.restart"))

    # ── Data ──────────────────────────────────────────────────

    def _refresh(self) -> None:
        # Clear stale preview state but keep user values scoped to their prompt.
        prev_id = self.current_prompt.id if self.current_prompt else None
        self._stash_current_var_values()
        self._clear_vars()
        self.current_prompt = None
        self.current_preview_llm = ""
        self.preview.clear()
        if hasattr(self, 'detail_title'):
            self.detail_title.setText('Sélectionner un prompt' if get_language() == 'fr' else 'Select a prompt')
        if hasattr(self, 'detail_meta'):
            self.detail_meta.setText('Choisissez un prompt dans la liste. Ctrl+2 liste · Ctrl+K recherche · Ctrl+N nouveau.' if get_language() == 'fr' else 'Choose a prompt from the list. Ctrl+2 list · Ctrl+K search · Ctrl+N new.')
        self.preview_llm_combo.hide()
        self.generate_btn.setEnabled(False)
        self.edit_btn.setEnabled(False)
        self.copy_btn.setEnabled(False)
        self.fav_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.fav_btn.setText(t("preview.favorite"))

        selected_cat = self.cat_combo.currentData()

        llm = self.llm_filter.currentData() or None
        fn = self.fn_filter.currentData() or None
        search = self.search_input.text().strip() or None
        raw_tags = self.tags_input.text().strip()
        tags = [t.strip() for t in raw_tags.split(",") if t.strip()] if raw_tags else None

        self.current_prompts = self.library.filter(
            category=selected_cat, llm=llm, function=fn, search=search, tags=tags
        )
        self._populate_prompt_list()
        self._update_stats()
        # restore selection for stable context
        if prev_id:
            for row in range(self.prompt_list.count()):
                it = self.prompt_list.item(row)
                if it and it.data(Qt.ItemDataRole.UserRole) == prev_id:
                    self.prompt_list.setCurrentRow(row)
                    break

    def _populate_prompt_list(self) -> None:
        self.prompt_list.blockSignals(True)
        self.prompt_list.clear()
        self.prompt_list.setItemDelegate(self._item_delegate)
        self._visible_prompts = sort_prompts_for_display(self.current_prompts, self.favorites)
        for p in self._visible_prompts:
            is_fav = p.id in self.favorites
            llm_count = len(p.variants)
            cat = p.category.replace("_", " ").title()
            fav_star = "★ " if is_fav else ""
            title = f"{fav_star}{p.title}"
            subtitle = f"{cat}  ·  {llm_count} LLMs  ·  {p.function}"
            tip = (
                f"{p.description or 'No description'}\n"
                f"Category: {cat}  ·  Function: {p.function}  ·  LLMs: {llm_count}\n"
                f"Variants: {', '.join(p.variants.keys())}"
            )
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, p.id)
            item.setData(Qt.ItemDataRole.UserRole + 1, (title, subtitle, tip))
            item.setToolTip(tip)
            self.prompt_list.addItem(item)
        self.prompt_list.blockSignals(False)
        # dev-first empty state + count
        count = len(self._visible_prompts)
        if hasattr(self, "prompt_count_label"):
            self.prompt_count_label.setText(str(count))
        if hasattr(self, "list_empty_label"):
            self.list_empty_label.setVisible(count == 0)
            self.prompt_list.setVisible(count != 0)

    def _update_stats(self) -> None:
        s = self.library.stats()
        errs = getattr(self.library, '_load_errors', [])
        parts = [
            f"{s['total_prompts']} prompts",
            f"{s['total_variants']} variants",
            f"{s['categories']} categories",
            f"{s['llms']} LLMs",
        ]
        if errs:
            parts.append(f"⚠ {len(errs)} load error(s)")
        self._style_status_bar(bool(errs))
        visible = len(getattr(self, "_visible_prompts", []))
        msg = "  ·  ".join(parts) + f"  |  showing {visible}"
        self.statusBar().showMessage(msg)
        # Update category combo (canonical selector; tests rely on it)
        self.cat_combo.blockSignals(True)
        current_cat = self.cat_combo.currentData()
        self.cat_combo.clear()
        self.cat_combo.addItem(t("filter.all_categories"), "")
        for c in self.library.categories:
            label = f"{c.icon} {c.name}" if c.icon else c.name
            self.cat_combo.addItem(label, c.id)
        idx = self.cat_combo.findData(current_cat)
        if idx >= 0:
            self.cat_combo.setCurrentIndex(idx)
        self.cat_combo.blockSignals(False)
        # Sync sidebar category list (dev-first navigation)
        if hasattr(self, "category_list"):
            self.category_list.blockSignals(True)
            self.category_list.clear()
            # "All" entry
            all_item = QListWidgetItem(f"All prompts  ({s['total_prompts']})")
            all_item.setData(Qt.ItemDataRole.UserRole, "")
            self.category_list.addItem(all_item)
            cat_counts: dict[str, int] = {}
            for pr in self.library.all_prompts:
                cat_counts[pr.category] = cat_counts.get(pr.category, 0) + 1
            for c in self.library.categories:
                count = cat_counts.get(c.id, 0)
                icon = (c.icon + " ") if c.icon else "• "
                it = QListWidgetItem(f"{icon}{c.name}  ({count})")
                it.setData(Qt.ItemDataRole.UserRole, c.id)
                self.category_list.addItem(it)
            sel = self.cat_combo.currentIndex()
            if sel >= 0:
                self.category_list.setCurrentRow(sel)
            self.category_list.blockSignals(False)
        # Update function filter
        self.fn_filter.blockSignals(True)
        current_fn = self.fn_filter.currentData()
        self.fn_filter.clear()
        self.fn_filter.addItem(t("filter.all_functions"), "")
        for fn in self.library.functions:
            self.fn_filter.addItem(fn.capitalize(), fn)
        idx = self.fn_filter.findData(current_fn)
        if idx >= 0:
            self.fn_filter.setCurrentIndex(idx)
        self.fn_filter.blockSignals(False)

    def _on_prompt_selected(self, row: Any) -> None:
        self._stash_current_var_values()
        self._clear_vars()
        self._saved_var_values = {}
        self.current_prompt = None
        self.preview_llm_combo.hide()
        visible_prompts = getattr(self, "_visible_prompts", self.current_prompts)
        if row < 0 or row >= len(visible_prompts):
            return
        p = visible_prompts[row]
        self.current_prompt = p
        self._saved_var_values = dict(self._var_values_by_prompt.get(p.id, {}))
        preferred_llm = self.llm_filter.currentData() or ""
        best_variant = p.best_variant(preferred_llm if preferred_llm else None)
        self.current_llm = preferred_llm or (best_variant.llm if best_variant else "")

        # Populate preview LLM switcher
        self.preview_llm_combo.blockSignals(True)
        self.preview_llm_combo.clear()
        best = p.best_variant(preferred_llm if preferred_llm else None)
        select_idx = 0
        for i, (llm_key, v) in enumerate(p.variants.items()):
            self.preview_llm_combo.addItem(f"{llm_key.capitalize()}", llm_key)
            if v is best:
                select_idx = i
        if len(p.variants) > 1:
            self.preview_llm_combo.setCurrentIndex(select_idx)
            self.preview_llm_combo.show()
        self.preview_llm_combo.blockSignals(False)

        self._show_variant(best.llm if best else "")
        self._refresh_vars()
        # detail header
        if hasattr(self, 'detail_title'):
            self.detail_title.setText(p.title)
        if hasattr(self, 'detail_meta'):
            cat = p.category.replace('_', ' ').title()
            llms = ', '.join(p.variants.keys()) or '-'
            self.detail_meta.setText(f"{cat}  ·  {p.function}  ·  {len(p.variants)} LLMs  ·  {llms}")
        self.generate_btn.setEnabled(True)
        self.edit_btn.setEnabled(True)
        self.copy_btn.setEnabled(True)
        self.fav_btn.setEnabled(True)
        self.export_btn.setEnabled(True)
        is_fav = p.id in self.favorites
        self.fav_btn.setText(t("preview.unfavorite") if is_fav else t("preview.favorite"))

    def _show_variant(self, llm_key: str) -> None:
        if not self.current_prompt or not llm_key:
            self.current_preview_llm = ""
            self.preview.setPlainText(self.current_prompt.description if self.current_prompt else "")
            return
        variant = self.current_prompt.variants.get(llm_key)
        if not variant:
            return
        self.current_preview_llm = llm_key
        self.preview.setPlainText(variant.prompt)
        self.statusBar().showMessage(
            f"{self.current_prompt.title}  ·  {llm_key.capitalize()}  ·  "
            f"{self.current_prompt.category.replace('_', ' ').title()}"
        )

    def _on_preview_llm_changed(self, idx: Any) -> None:
        llm = self.preview_llm_combo.currentData()
        if llm and self.current_prompt:
            self._show_variant(llm)
            self._refresh_vars()

    def _refresh_vars(self) -> None:
        if not self.current_prompt:
            return
        self._clear_vars()
        detected = (
            set(self.current_prompt.detect_variables(self.current_preview_llm))
            if self.current_preview_llm
            else set()
        )
        if self.current_preview_llm:
            variant = self.current_prompt.variants.get(self.current_preview_llm)
            if variant:
                detected |= {
                    name.strip()
                    for name in re.findall(r"\{\{([^{}]+)\}\}", variant.prompt)
                    if name.strip()
                }
        vars_needed = sorted(detected | set(self.current_prompt.variables))
        if vars_needed:
            for i, var in enumerate(vars_needed):
                lbl = QLabel(f"{var.replace('_', ' ').lower()}")
                lbl.setStyleSheet(f"color:{self._pal.text_dim}; font-size:11px;")
                inp = QLineEdit()
                inp.setPlaceholderText(f"Enter {var.replace('_', ' ').lower()}...")
                if var in ("PROJECT_NAME", "PROJECT"):
                    inp.setPlaceholderText("Project name...")
                # Restore previously saved value
                if var in self._saved_var_values:
                    inp.setText(self._saved_var_values[var])
                self.vars_grid.addWidget(lbl, i, 0)
                self.vars_grid.addWidget(inp, i, 1)
                self.var_inputs[var] = inp
        else:
            no_vars = QLabel(t("preview.no_variables"))
            no_vars.setStyleSheet(f"color:{self._pal.text_muted}; font-size:11px; padding:4px 0;")
            self.vars_grid.addWidget(no_vars, 0, 0, 1, 2)
            self.var_inputs["_nolabel"] = no_vars

    def _stash_current_var_values(self) -> None:
        """Keep variable values associated with their prompt while navigating."""
        if not self.current_prompt:
            return
        values = {
            var: widget.text()
            for var, widget in self.var_inputs.items()
            if isinstance(widget, QLineEdit) and widget.text()
        }
        if values:
            self._var_values_by_prompt[self.current_prompt.id] = values
        else:
            self._var_values_by_prompt.pop(self.current_prompt.id, None)

    def _clear_vars(self) -> None:
        for var, w in self.var_inputs.items():
            if isinstance(w, QLineEdit):
                self._saved_var_values[var] = w.text()
        self.var_inputs = {}
        while self.vars_grid.count():
            item = self.vars_grid.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widget.deleteLater()

    def _gather_values(self)-> dict[str, str]:
        values = {}
        for var, widget in self.var_inputs.items():
            if var == "_nolabel":
                continue
            if isinstance(widget, QLineEdit):
                val = widget.text().strip()
                if val:
                    values[var] = val
        return values

    def _generate(self) -> None:
        if not self.current_prompt:
            return
        variant = self.current_prompt.variants.get(self.current_preview_llm) or self.current_prompt.best_variant(self.current_llm or None)
        if not variant:
            return
        values = self._gather_values()
        text = variant.prompt
        for key, val in values.items():
            text = text.replace(f"{{{{{key}}}}}", val)
        self.preview.setPlainText(text)
        unresolved = sorted({
            name.strip()
            for name in re.findall(r"\{\{([^{}]+)\}\}", text)
            if name.strip()
        })
        if unresolved:
            self.statusBar().showMessage(t("status.unresolved").format(vars=", ".join(unresolved)))
        else:
            self.statusBar().showMessage(t("status.generated"))

    def _copy(self) -> None:
        text = self.preview.toPlainText()
        if not text:
            return
        QApplication.clipboard().setText(text)
        self.copy_btn.setText(t("copy.done"))
        QTimer.singleShot(1500, lambda: self.copy_btn.setText(t("preview.copy")))

    # ── Generator Tab ─────────────────────────────────────────

    def _build_prompt_list_panel(self, body: QSplitter) -> None:
        center = QFrame()
        center.setObjectName("promptPane")
        center.setMinimumWidth(CENTER_MIN_W)
        cl = QVBoxLayout(center)
        cl.setContentsMargins(10, 10, 10, 10)
        cl.setSpacing(8)

        center_row = QHBoxLayout()
        center_header = QLabel(t("center.prompts"))
        self._style_section_label(center_header)
        center_row.addWidget(center_header)
        center_row.addStretch()
        self.prompt_count_label = QLabel("")
        self._style_meta_label(self.prompt_count_label)
        center_row.addWidget(self.prompt_count_label)
        cl.addLayout(center_row)

        self.prompt_list = QListWidget()
        self.prompt_list.currentRowChanged.connect(self._on_prompt_selected)
        self.prompt_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.prompt_list.customContextMenuRequested.connect(self._prompt_context_menu)
        self.prompt_list.setUniformItemSizes(True)
        self.prompt_list.setSpacing(2)
        cl.addWidget(self.prompt_list, stretch=1)

        self.list_empty_label = QLabel("No prompts match the current filters.\nCtrl+N new prompt · Ctrl+Shift+K clear search · Data > Import")
        self.list_empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.list_empty_label.setWordWrap(True)
        self._style_empty_state(self.list_empty_label)
        self.list_empty_label.hide()
        cl.addWidget(self.list_empty_label)

        body.addWidget(center)

    def _build_sidebar(self, body: QSplitter) -> QFrame:
        left = QFrame()
        left.setObjectName("sidebar")
        left.setMinimumWidth(SIDEBAR_MIN_W)
        left.setMaximumWidth(SIDEBAR_MAX_W)
        left.setStyleSheet(f"QFrame#sidebar{{background:{self._pal.darker_bg}; border-right:1px solid {self._pal.border};}}")
        ll = QVBoxLayout(left)
        ll.setContentsMargins(10, 10, 10, 10)
        ll.setSpacing(8)

        nav_label = QLabel("WORKSPACE" if get_language() == 'en' else "ESPACE DE TRAVAIL")
        self._style_section_label(nav_label)
        ll.addWidget(nav_label)

        # Keep cat_combo as the canonical selector (tests + _refresh rely on it).
        self.cat_combo = QComboBox()
        self.cat_combo.currentIndexChanged.connect(self._on_category_combo_changed)
        ll.addWidget(self.cat_combo)

        self.category_list = QListWidget()
        self.category_list.setObjectName("categoryList")
        self.category_list.currentRowChanged.connect(self._on_category_list_changed)
        self.category_list.setSpacing(2)
        ll.addWidget(self.category_list, stretch=1)

        self.sidebar_hint = QLabel("Ctrl+1 sidebar · Ctrl+2 liste · Ctrl+3 détail · Ctrl+K recherche" if get_language() == 'fr' else "Ctrl+1 sidebar · Ctrl+2 list · Ctrl+3 detail · Ctrl+K search")
        self.sidebar_hint.setWordWrap(True)
        self._style_meta_label(self.sidebar_hint)
        ll.addWidget(self.sidebar_hint)

        body.addWidget(left)
        return left

    def _build_preview_tab(self) -> None:
        # ── Tab 1: Preview / detail (dev-first workbench) ──
        preview_tab = QWidget()
        pt_layout = QVBoxLayout(preview_tab)
        pt_layout.setContentsMargins(10, 10, 10, 10)
        pt_layout.setSpacing(8)

        detail_header = QHBoxLayout()
        self.detail_title = QLabel("Sélectionner un prompt" if get_language() == 'fr' else "Select a prompt")
        self._style_title_label(self.detail_title)
        detail_header.addWidget(self.detail_title, stretch=1)
        self.preview_llm_combo = QComboBox()
        self.preview_llm_combo.hide()
        self.preview_llm_combo.setFixedWidth(140)
        self.preview_llm_combo.currentIndexChanged.connect(self._on_preview_llm_changed)
        detail_header.addWidget(self.preview_llm_combo)
        pt_layout.addLayout(detail_header)

        self.detail_meta = QLabel("Choisissez un prompt dans la liste. Ctrl+2 liste · Ctrl+K recherche · Ctrl+N nouveau." if get_language() == 'fr' else "Choose a prompt from the list. Ctrl+2 list · Ctrl+K search · Ctrl+N new.")
        self.detail_meta.setWordWrap(True)
        self._style_meta_label(self.detail_meta)
        pt_layout.addWidget(self.detail_meta)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setPlaceholderText("Prompt content will appear here…")
        pt_layout.addWidget(self.preview, stretch=3)

        self.vars_group = QGroupBox(t("preview.variables"))
        self.vars_grid = QGridLayout(self.vars_group)
        self.vars_grid.setSpacing(6)
        pt_layout.addWidget(self.vars_group)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        self.generate_btn = QPushButton(t("preview.generate"))
        self.generate_btn.clicked.connect(self._generate)
        self.generate_btn.setToolTip("Générer le prompt avec les variables" if get_language() == 'fr' else "Generate prompt with variables")
        self._btn_primary(self.generate_btn)
        btn_row.addWidget(self.generate_btn)

        self.edit_btn = QPushButton(t("preview.edit"))
        self.edit_btn.setToolTip("Edit this prompt (Ctrl+E)")
        self.edit_btn.clicked.connect(lambda: self._edit_prompt())
        self.edit_btn.setEnabled(False)
        btn_row.addWidget(self.edit_btn)

        self.copy_btn = QPushButton(t("preview.copy"))
        self.copy_btn.setToolTip("Copy prompt text to clipboard")
        self.copy_btn.clicked.connect(self._copy)
        btn_row.addWidget(self.copy_btn)

        self.fav_btn = QPushButton(t("preview.favorite"))
        self.fav_btn.setToolTip("Toggle favorite")
        self.fav_btn.clicked.connect(self._toggle_current_fav)
        self.fav_btn.setEnabled(False)
        btn_row.addWidget(self.fav_btn)

        self.export_btn = QPushButton(t("preview.export"))
        self.export_btn.setToolTip("Export this prompt to a file")
        self.export_btn.clicked.connect(self._export_prompt)
        self.export_btn.setEnabled(False)
        btn_row.addWidget(self.export_btn)

        pt_layout.addLayout(btn_row)
        self.right_tabs.addTab(preview_tab, "Preview")

    def _build_generator_tab(self, rl: QVBoxLayout) -> None:
        # ── Tab 2: Generator ──
        gen_tab = QWidget()
        gen_outer = QVBoxLayout(gen_tab)
        gen_outer.setContentsMargins(0, 0, 0, 0)
        gen_outer.setSpacing(0)
        gen_scroll = QScrollArea()
        gen_scroll.setWidgetResizable(True)
        gen_scroll.setFrameShape(QFrame.Shape.NoFrame)
        gen_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        gen_inner = QWidget()
        gen_layout = QVBoxLayout(gen_inner)
        gen_layout.setContentsMargins(12, 12, 12, 12)
        gen_layout.setSpacing(8)

        gen_layout.addWidget(QLabel(t("generator.desc_label")))
        self.gen_description = QTextEdit()
        self.gen_description.setPlaceholderText(t("generator.placeholder"))
        self.gen_description.setMinimumHeight(90)
        self.gen_description.setMaximumHeight(140)
        gen_layout.addWidget(self.gen_description)
        self.gen_composed_preview = QLabel("")
        self.gen_composed_preview.setWordWrap(True)
        self.gen_composed_preview.setStyleSheet(f"color:{self._pal.text_dim}; font-size:10px; padding:2px 2px;")
        self.gen_composed_preview.setVisible(False)
        gen_layout.addWidget(self.gen_composed_preview)
        self.gen_dirty_label = QLabel("")
        self._style_meta_label(self.gen_dirty_label)
        self.gen_dirty_label.setVisible(False)
        gen_layout.addWidget(self.gen_dirty_label)
        self.gen_description.textChanged.connect(self._update_gen_composed_preview)
        self.gen_description.textChanged.connect(self._mark_generator_dirty)

        # Assisted choices (optional) - compact, non-blocking
        self._build_generator_options(gen_layout)

        sug_row = QGridLayout()
        sug_row.setHorizontalSpacing(6)
        sug_row.setVerticalSpacing(4)
        self.gen_level = QComboBox()
        for lk, lv in LEVELS.items():
            self.gen_level.addItem(f"{lv['label']} — {lv['description']}", lk)
        self.gen_level.setCurrentIndex(3)
        self.gen_level.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.gen_level.setMinimumContentsLength(10)
        sug_row.addWidget(QLabel(t("generator.level")), 0, 0)
        sug_row.addWidget(self.gen_level, 0, 1)

        self.gen_category = QComboBox()
        self.gen_category.addItem("(auto-suggest)", "")
        for c in self.library.categories:
            self.gen_category.addItem(c.name, c.id)
        self.gen_category.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.gen_category.setMinimumContentsLength(8)
        sug_row.addWidget(QLabel(t("generator.category")), 0, 2)
        sug_row.addWidget(self.gen_category, 0, 3)

        self.gen_function = QComboBox()
        self.gen_function.addItem("(auto-suggest)", "")
        for fn in self.library.functions:
            self.gen_function.addItem(fn.capitalize(), fn)
        self.gen_function.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.gen_function.setMinimumContentsLength(8)
        sug_row.addWidget(QLabel(t("generator.function")), 1, 0)
        sug_row.addWidget(self.gen_function, 1, 1)

        self.gen_llm = QComboBox()
        for llm in LLM_CHOICES:
            self.gen_llm.addItem(llm.capitalize(), llm)
        self.gen_llm.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.gen_llm.setMinimumContentsLength(6)
        sug_row.addWidget(QLabel(t("generator.llm")), 1, 2)
        sug_row.addWidget(self.gen_llm, 1, 3)
        sug_row.setColumnStretch(1, 1)
        sug_row.setColumnStretch(3, 1)
        gen_layout.addLayout(sug_row)

        act_row = QHBoxLayout()
        act_row.setSpacing(6)
        suggest_btn = QPushButton(t("generator.auto_suggest"))
        suggest_btn.setToolTip("Auto-detect category & function from description")
        suggest_btn.clicked.connect(self._gen_suggest)
        self._btn_secondary(suggest_btn)
        act_row.addWidget(suggest_btn)
        act_row.addStretch()
        self.gen_generate_btn = QPushButton(t("generator.generate"))
        self.gen_generate_btn.clicked.connect(self._gen_generate)
        self._btn_primary(self.gen_generate_btn)
        self.gen_generate_btn.setStyleSheet(self.gen_generate_btn.styleSheet() + "padding:8px 24px;")
        act_row.addWidget(self.gen_generate_btn)
        self.gen_save_btn = QPushButton(t("generator.save"))
        self.gen_save_btn.clicked.connect(self._gen_save)
        self.gen_save_btn.setEnabled(False)
        self._btn_primary(self.gen_save_btn, self._pal.green)
        act_row.addWidget(self.gen_save_btn)
        self.gen_preview = QTextEdit()
        self.gen_preview.setReadOnly(True)
        self.gen_preview.setPlaceholderText("Generated prompt will appear here...")
        gen_layout.addWidget(self.gen_preview, stretch=1)

        gen_scroll.setWidget(gen_inner)
        gen_outer.addWidget(gen_scroll, stretch=1)

        # Keep action buttons always visible (outside scroll)
        act_bar = QFrame()
        act_bar.setStyleSheet(f"QFrame{{background:{self._pal.darker_bg}; border-top:1px solid {self._pal.border};}}")
        act_bar_layout = QHBoxLayout(act_bar)
        act_bar_layout.setContentsMargins(12, 8, 12, 8)
        act_bar_layout.setSpacing(8)
        act_bar_layout.addWidget(suggest_btn)
        act_bar_layout.addStretch()
        act_bar_layout.addWidget(self.gen_generate_btn)
        act_bar_layout.addWidget(self.gen_save_btn)
        gen_outer.addWidget(act_bar)

        self.right_tabs.addTab(gen_tab, "Generator")

    def _build_generator_options(self, parent_layout: QVBoxLayout) -> None:
        """Optional assisted choices (no dependency, keyboard-accessible)."""
        self.gen_task_checks: list[QCheckBox] = []
        self.gen_constraint_checks: list[QCheckBox] = []

        box = QGroupBox()
        box.setStyleSheet("QGroupBox{margin-top:4px; border:1px solid " + self._pal.border + "; border-radius:6px;}")
        box_outer = QVBoxLayout(box)
        box_outer.setContentsMargins(8, 6, 8, 6)
        box_outer.setSpacing(4)
        toggle_row = QHBoxLayout()
        _lang = get_language()
        def _opt_label(label: str) -> str:
            parts = label.split(' / ')
            return parts[0] if _lang == 'fr' else (parts[1] if len(parts) > 1 else parts[0])
        self._opt_label = _opt_label
        _opts_title = ("Options assistées (optionnel)" if _lang == 'fr' else "Assisted options (optional)")
        self.gen_options_toggle = QPushButton("▶ " + _opts_title)
        self.gen_options_toggle.setToolTip("Afficher/masquer les options assistées" if _lang == 'fr' else "Show/hide assisted options")
        self.gen_options_toggle.setCheckable(True)
        self.gen_options_toggle.setChecked(False)
        self.gen_options_toggle.setFlat(True)
        self.gen_options_toggle.setStyleSheet(f"text-align:left; font-weight:600; color:{self._pal.text}; padding:2px;")
        toggle_row.addWidget(self.gen_options_toggle, stretch=1)
        box_outer.addLayout(toggle_row)
        box_scroll = QScrollArea()
        box_scroll.setWidgetResizable(True)
        box_scroll.setFrameShape(QFrame.Shape.NoFrame)
        box_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        box_scroll.setMaximumHeight(160)
        box_scroll.setVisible(False)
        box_inner = QWidget()
        v = QVBoxLayout(box_inner)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(4)

        # Row 1: task type (multi) + format/detail/audience (single)
        top = QGridLayout()
        top.setHorizontalSpacing(8)
        top.setVerticalSpacing(2)
        _lbl_task = QLabel("Tâche" if _lang == 'fr' else "Task")
        _lbl_task.setToolTip("Type de travail demandé (plusieurs choix possibles)" if _lang == 'fr' else "Type of work requested (multiple choices allowed)")
        top.addWidget(_lbl_task, 0, 0)
        task_grid = QGridLayout()
        task_grid.setHorizontalSpacing(10)
        task_grid.setVerticalSpacing(2)
        for i, (key, label) in enumerate(TASK_CHOICES):
            cb = QCheckBox(_opt_label(label))
            cb.setToolTip(label)
            cb.setProperty('choice_key', key)
            cb.toggled.connect(self._update_gen_choices_summary)
            self.gen_task_checks.append(cb)
            task_grid.addWidget(cb, i // 3, i % 3)
        top.addLayout(task_grid, 0, 1, 1, 5)

        _lbl_fmt = QLabel("Format")
        _lbl_fmt.setToolTip("Format de sortie souhaité" if _lang == 'fr' else "Desired output format")
        top.addWidget(_lbl_fmt, 1, 0)
        self.gen_format = QComboBox()
        self.gen_format.addItem("(aucun)" if _lang == "fr" else "(none)", "")
        for k, lab in FORMAT_CHOICES:
            self.gen_format.addItem(_opt_label(lab), k)
        self.gen_format.currentIndexChanged.connect(self._update_gen_choices_summary)
        top.addWidget(self.gen_format, 1, 1)

        _lbl_detail = QLabel("Détail" if _lang == 'fr' else "Detail")
        _lbl_detail.setToolTip("Niveau de détail de la réponse" if _lang == 'fr' else "Level of detail in the response")
        top.addWidget(_lbl_detail, 1, 2)
        self.gen_detail = QComboBox()
        self.gen_detail.addItem("(aucun)" if _lang == "fr" else "(none)", "")
        for k, lab in DETAIL_CHOICES:
            self.gen_detail.addItem(_opt_label(lab), k)
        self.gen_detail.currentIndexChanged.connect(self._update_gen_choices_summary)
        top.addWidget(self.gen_detail, 1, 3)

        _lbl_aud = QLabel("Public" if _lang == 'fr' else "Audience")
        _lbl_aud.setToolTip("Public cible de la réponse" if _lang == 'fr' else "Target audience for the response")
        top.addWidget(_lbl_aud, 1, 4)
        self.gen_audience = QComboBox()
        self.gen_audience.addItem("(aucun)" if _lang == "fr" else "(none)", "")
        for k, lab in AUDIENCE_CHOICES:
            self.gen_audience.addItem(_opt_label(lab), k)
        self.gen_audience.currentIndexChanged.connect(self._update_gen_choices_summary)
        top.addWidget(self.gen_audience, 1, 5)
        v.addLayout(top)

        # Constraints (multi) - compact grid (uses width, not height)
        _lbl_cons = QLabel("Contraintes" if _lang == 'fr' else "Constraints")
        _lbl_cons.setToolTip("Contraintes à appliquer (plusieurs choix possibles)" if _lang == 'fr' else "Constraints to apply (multiple choices allowed)")
        v.addWidget(_lbl_cons)
        cg = QGridLayout()
        cg.setHorizontalSpacing(10)
        cg.setVerticalSpacing(1)
        for i, (key, label) in enumerate(CONSTRAINT_CHOICES):
            cb = QCheckBox(_opt_label(label))
            cb.setToolTip(label)
            cb.setProperty('choice_key', key)
            cb.toggled.connect(self._update_gen_choices_summary)
            self.gen_constraint_checks.append(cb)
            cg.addWidget(cb, i, 0)
        v.addLayout(cg)

        # Footer: active summary + reset
        footer = QHBoxLayout()
        self.gen_choices_summary = QLabel("Aucun choix assisté sélectionné." if _lang == 'fr' else "No assisted choices selected.")
        self._style_meta_label(self.gen_choices_summary)
        self.gen_choices_summary.setWordWrap(True)
        footer.addWidget(self.gen_choices_summary, stretch=1)
        clear_btn = QPushButton("Tout désélectionner" if _lang == 'fr' else "Clear selections")
        clear_btn.setToolTip("Décoche toutes les options assistées" if _lang == 'fr' else "Uncheck all assisted options")
        clear_btn.clicked.connect(self._reset_generator_options)
        footer.addWidget(clear_btn)
        reset = QPushButton("Réinitialiser" if _lang == 'fr' else "Reset")
        reset.setToolTip("Efface les options assistées (le texte libre est conservé)" if _lang == 'fr' else "Clear assisted options (free text is preserved)")
        reset.clicked.connect(self._reset_generator_options)
        footer.addWidget(reset)
        v.addLayout(footer)

        box_scroll.setWidget(box_inner)
        box_outer.addWidget(box_scroll)
        def _toggle_opts(checked: bool) -> None:
            box_scroll.setVisible(checked)
            self.gen_options_toggle.setText(("▼ " if checked else "▶ ") + _opts_title)
        self.gen_options_toggle.toggled.connect(_toggle_opts)
        self.gen_options_box = box
        self.gen_options_scroll = box_scroll
        parent_layout.addWidget(box)

    def _collect_generator_options(self) -> GeneratorOptions:
        tasks = [str(cb.property('choice_key')) for cb in getattr(self, 'gen_task_checks', []) if cb.isChecked()]
        constraints = [str(cb.property('choice_key')) for cb in getattr(self, 'gen_constraint_checks', []) if cb.isChecked()]
        return GeneratorOptions(
            tasks=tasks,
            output_format=str(self.gen_format.currentData() or "") if hasattr(self, 'gen_format') else "",
            detail=str(self.gen_detail.currentData() or "") if hasattr(self, 'gen_detail') else "",
            constraints=constraints,
            audience=str(self.gen_audience.currentData() or "") if hasattr(self, 'gen_audience') else "",
        )

    def _update_gen_choices_summary(self, *_args: object) -> None:
        opts = self._collect_generator_options()
        active: list[str] = []
        active.extend(opts.tasks)
        if opts.output_format:
            active.append(opts.output_format)
        if opts.detail:
            active.append(opts.detail)
        if opts.audience:
            active.append(opts.audience)
        active.extend(opts.constraints)
        if not active:
            self.gen_choices_summary.setText("Aucun choix assisté sélectionné." if get_language() == 'fr' else "No assisted choices selected.")
        else:
            prefix = "Choix actifs" if get_language() == 'fr' else "Active choices"
            self.gen_choices_summary.setText(f"{prefix} ({len(active)}): {', '.join(active)}")
        self._update_gen_composed_preview()
        self._mark_generator_dirty()

    def _mark_generator_dirty(self, *_args: object) -> None:
        if hasattr(self, 'gen_dirty_label'):
            self.gen_dirty_label.setText("● Modifications non enregistrées" if get_language() == 'fr' else "● Unsaved changes")
            self.gen_dirty_label.setVisible(True)

    def _clear_generator_dirty(self) -> None:
        if hasattr(self, 'gen_dirty_label'):
            self.gen_dirty_label.clear()
            self.gen_dirty_label.setVisible(False)

    def _update_gen_composed_preview(self, *_args: object) -> None:
        if not hasattr(self, 'gen_composed_preview') or not hasattr(self, 'gen_description'):
            return
        desc = self.gen_description.toPlainText().strip()
        opts = self._collect_generator_options() if hasattr(self, '_collect_generator_options') else GeneratorOptions()
        composed = compose_description(desc, tasks=opts.tasks, output_format=opts.output_format, detail=opts.detail, constraints=opts.constraints, audience=opts.audience)
        if composed and composed != desc:
            prefix = "Instruction composée : " if get_language() == 'fr' else "Composed instruction: "
            preview = composed.replace('\n', ' ')
            if len(preview) > 180:
                preview = preview[:177] + '...'
            self.gen_composed_preview.setText(prefix + preview)
            self.gen_composed_preview.setVisible(True)
        else:
            self.gen_composed_preview.clear()
            self.gen_composed_preview.setVisible(False)

    def _reset_generator_options(self) -> None:
        for cb in getattr(self, 'gen_task_checks', []):
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)
        for cb in getattr(self, 'gen_constraint_checks', []):
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)
        for name in ('gen_format', 'gen_detail', 'gen_audience'):
            w = getattr(self, name, None)
            if w is not None:
                w.blockSignals(True)
                w.setCurrentIndex(0)
                w.blockSignals(False)
        self._update_gen_choices_summary()

    def _gen_suggest(self) -> None:
        desc = self.gen_description.toPlainText().strip()
        if not desc:
            return
        result = suggest(desc)
        cid = result["category"]
        fn = result["function"]
        # Set category combo
        for i in range(self.gen_category.count()):
            if self.gen_category.itemData(i) == cid:
                self.gen_category.setCurrentIndex(i)
                break
        # Set function combo
        for i in range(self.gen_function.count()):
            if self.gen_function.itemData(i) == fn:
                self.gen_function.setCurrentIndex(i)
                break
        self.statusBar().showMessage(
            f"Suggested: category={result['category']}, function={result['function']}"
        )

    def _gen_generate(self) -> None:
        desc = self.gen_description.toPlainText().strip()
        opts = self._collect_generator_options() if hasattr(self, '_collect_generator_options') else GeneratorOptions()
        composed = compose_description(
            desc,
            tasks=opts.tasks,
            output_format=opts.output_format,
            detail=opts.detail,
            constraints=opts.constraints,
            audience=opts.audience,
        )
        if not composed:
            QMessageBox.information(self, t("generation.input.title"), t("generation.input.body"))
            return
        level = self.gen_level.currentData()
        cat = self.gen_category.currentData() or None
        fn = self.gen_function.currentData() or None
        llm = self.gen_llm.currentData()
        try:
            self._generated = generate(composed, level=level, category=cat, function=fn, llm=llm)
            # preserve original user description as visible source; prompt is composed
            if desc and composed != desc:
                self._generated.description = desc
            self.gen_preview.setPlainText(self._generated.prompt)
            self.gen_save_btn.setEnabled(True)
            self.right_tabs.setTabText(1, f"Generator · {self._generated.id}")
            self.statusBar().showMessage(
                f"Generated: {self._generated.title} ({self._generated.level}, {self._generated.category})"
            )
        except Exception as e:
            QMessageBox.warning(self, t("generation.error.title"), str(e))
            logger.exception("Prompt generation failed")

    def _gen_save(self) -> None:
        if not hasattr(self, '_generated') or not self._generated:
            return
        try:
            path = self._generated.save_to_library(self.library.library_dir)
            self.gen_save_btn.setEnabled(False)
            self.gen_save_btn.setText(t("generator.saved"))
            self.right_tabs.setTabText(1, "Generator")
            self.library.reload()
            self._refresh_after_change()
            self._clear_generator_dirty()
            self.statusBar().showMessage(f"Saved to library: {path.name}")
            QTimer.singleShot(2000, lambda: self.gen_save_btn.setText(t("generator.save")))
        except Exception as e:
            QMessageBox.warning(self, t("save.error"), str(e))
            logger.exception("Failed to save generated prompt")


# ── Entry ─────────────────────────────────────────────────────

def main() -> None:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Single source of truth: the centralized design system drives both the
    # Qt stylesheet and the QPalette. Theme is selectable via PROMPTFORGE_THEME
    # (dark default, light available); an unknown value falls back to dark.
    theme_name = get_theme()
    pal = design_palette(theme_name)
    app.setStyleSheet(base_stylesheet(pal))
    qpalette = QPalette()
    qpalette.setColor(QPalette.ColorRole.Window, QColor(pal.dark_bg))
    qpalette.setColor(QPalette.ColorRole.WindowText, QColor(pal.text))
    qpalette.setColor(QPalette.ColorRole.Base, QColor(pal.surface))
    qpalette.setColor(QPalette.ColorRole.Text, QColor(pal.text))
    app.setPalette(qpalette)

    font = QFont("Segoe UI", 9)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    win = PromptForgeGUI()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
