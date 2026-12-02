#!/usr/bin/env python3
"""PromptForge v0.2.1 — Professional Prompt Engineering Toolkit."""

from __future__ import annotations

import copy
import json
import logging
import re
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QFileSystemWatcher, QRect, QSize, Qt, QTimer, QUrl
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
    QSplitter,
    QStyle,
    QStyledItemDelegate,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from promptforge import PromptLibrary, __version__
from promptforge.core.models import LLM_CHOICES, Prompt
from promptforge.core.paths import ensure_dir, user_data_dir
from promptforge.core.presentation import sort_prompts_for_display
from promptforge.editor import PromptEditor
from promptforge.generator import LEVELS, generate, suggest
from promptforge.theme import (
    ACCENT,
    ACCENT_GLOW,
    ACCENT_GLOW_QT,
    BORDER,
    DARK_BG,
    DARKER_BG,
    FONT_FAMILY,
    GREEN,
    MONO,
    RED,
    SURFACE,
    TEXT,
    TEXT_DIM,
    TEXT_MUTED,
)

logger = logging.getLogger(__name__)

STYLE = f"""
QMainWindow, QWidget {{ background:{DARK_BG}; color:{TEXT}; font-family:{FONT_FAMILY}; }}
QGroupBox {{
    font-size: 10px; font-weight: 700; color:{TEXT_DIM};
    border: 1px solid {BORDER}; border-radius: 6px;
    margin-top: 14px; padding: 16px 12px 8px; letter-spacing: 0.5px;
    text-transform: uppercase;
}}
QGroupBox::title {{
    subcontrol-origin: margin; subcontrol-position: top left;
    padding: 0 8px; background:{DARK_BG}; color:{ACCENT};
}}
QSplitter::handle {{ background:{BORDER}; width: 1px; }}
QListWidget {{
    background:{SURFACE}; border: 1px solid {BORDER}; border-radius: 6px;
    font-size: 12px; color:{TEXT}; outline: none;
    padding: 2px;
}}
QListWidget::item {{
    padding: 8px 12px; border-bottom: 1px solid {BORDER};
    border-radius: 4px; margin: 0 2px;
}}
QListWidget::item:selected {{
    background:{ACCENT}; color:{DARKER_BG}; font-weight: 600;
}}
QListWidget::item:hover:!selected {{
    background: {ACCENT_GLOW}; color: {ACCENT};
}}
QLineEdit {{
    background:{SURFACE}; color:{TEXT}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 8px 12px; font-size: 12px;
}}
QLineEdit:focus {{ border-color: {ACCENT}; }}
QTextEdit {{
    background:{SURFACE}; color:{TEXT}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 12px; font-size: 12px;
    font-family: {MONO};
}}
QComboBox {{
    background:{SURFACE}; color:{TEXT}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 6px 10px; font-size: 12px;
    min-height: 20px;
}}
QComboBox:hover {{ border-color: {ACCENT}; }}
QComboBox::drop-down {{ border: none; padding-right: 8px; }}
QComboBox QAbstractItemView {{
    background:{SURFACE}; color:{TEXT}; border: 1px solid {BORDER};
    selection-background-color: {ACCENT}; selection-color: {DARKER_BG};
}}
QPushButton {{
    background: transparent; color: {TEXT};
    border: 1px solid {BORDER}; border-radius: 6px;
    padding: 8px 16px; font-size: 12px; font-weight: 600;
}}
QPushButton:hover {{
    background: {ACCENT_GLOW}; border-color: {ACCENT}; color: {ACCENT};
}}
QPushButton:pressed {{
    background: {ACCENT}; color: {DARKER_BG};
}}
QPushButton:disabled {{
    color: {TEXT_MUTED}; border-color: {BORDER}; background: transparent;
}}
QScrollBar:vertical {{
    background: {DARK_BG}; width: 8px; border: none;
}}
QScrollBar::handle:vertical {{
    background: {BORDER}; border-radius: 4px; min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: {TEXT_DIM}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""

def _badge(text: str, color: str = ACCENT) -> str:
    return f"<span style='color:{color}; font-size:10px; font-weight:600; background:{color}22; padding:2px 6px; border-radius:3px;'>{text}</span>"


def _open_path_in_file_manager(path: Path) -> None:
    """Reveal a file in the platform file manager without assuming Explorer."""
    if sys.platform == "win32":
        try:
            subprocess.run(["explorer", "/select,", str(path)], check=False)
            return
        except FileNotFoundError:
            pass
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))


class PromptItemDelegate(QStyledItemDelegate):
    """Custom delegate that renders two-line prompt items with selection highlighting."""

    def paint(self, painter, option, index):
        painter.save()
        # Selection background
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, QColor(ACCENT))
            title_color = QColor(DARKER_BG)
            subtitle_color = QColor(DARKER_BG)
            subtitle_color.setAlpha(180)
        elif option.state & QStyle.StateFlag.State_MouseOver:
            painter.fillRect(option.rect, QColor(ACCENT_GLOW_QT))
            title_color = QColor(ACCENT)
            subtitle_color = QColor(TEXT_DIM)
        else:
            title_color = QColor(TEXT)
            subtitle_color = QColor(TEXT_MUTED)

        data = index.data(Qt.ItemDataRole.UserRole + 1)
        if not data:
            painter.restore()
            super().paint(painter, option, index)
            return

        title, subtitle, tooltip = data
        rect = option.rect.adjusted(10, 6, -10, -6)
        title_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        subtitle_font = QFont("Segoe UI", 8)

        painter.setFont(title_font)
        title_rect = QRect(rect.x(), rect.y(), rect.width(), 22)
        painter.setPen(title_color)
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)

        painter.setFont(subtitle_font)
        sub_rect = QRect(rect.x(), rect.y() + 20, rect.width(), 16)
        painter.setPen(subtitle_color)
        painter.drawText(sub_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, subtitle)

        painter.restore()

    def sizeHint(self, option, index):
        return QSize(200, 46)


# ── Main Window ───────────────────────────────────────────────

class PromptForgeGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"PromptForge v{__version__}")
        self.resize(1280, 780)
        self.setStyleSheet(STYLE)

        self.library = PromptLibrary()
        self.current_prompts: list[Prompt] = []
        self.current_prompt: Prompt | None = None
        self.current_llm: str = ""
        self.current_preview_llm: str = ""
        self.var_inputs: dict[str, QLineEdit] = {}
        self._saved_var_values: dict[str, str] = {}
        self._var_values_by_prompt: dict[str, dict[str, str]] = {}

        data_dir = ensure_dir(user_data_dir())
        self.favs_file = data_dir / "favorites.json"
        self.geo_file = data_dir / "geometry.json"
        self._migrate_legacy_user_files()
        self.favorites: set[str] = self._load_favorites()

        self._item_delegate = PromptItemDelegate()

        self._build_ui()
        self._restore_geometry()
        self._build_shortcuts()
        self._setup_watcher()
        self._refresh()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header bar ──
        header = QFrame()
        header.setFixedHeight(48)
        header.setStyleSheet(f"background:{DARKER_BG}; border-bottom:1px solid {BORDER};")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(16, 0, 16, 0)

        title = QLabel("◆ PromptForge")
        title.setStyleSheet(f"color:{ACCENT}; font-size:16px; font-weight:700;")
        hl.addWidget(title)

        hl.addStretch()

        about_btn = QPushButton("?")
        about_btn.setFixedWidth(28)
        about_btn.setStyleSheet(f"background:transparent; color:{TEXT_DIM}; border:1px solid {BORDER}; border-radius:4px; font-weight:700; font-size:12px;")
        about_btn.clicked.connect(self._show_about)
        hl.addWidget(about_btn)

        new_btn = QPushButton("+ New Prompt")
        new_btn.setToolTip("Create a new prompt (Ctrl+N)")
        new_btn.clicked.connect(self._new_prompt)
        new_btn.setStyleSheet(f"background:{GREEN}; color:{DARKER_BG}; font-weight:700; border:none; border-radius:4px; padding:6px 14px; font-size:11px;")
        hl.addWidget(new_btn)

        self.llm_filter = QComboBox()
        self.llm_filter.addItem("All LLMs", "")
        for llm in LLM_CHOICES:
            self.llm_filter.addItem(llm.capitalize(), llm)
        self.llm_filter.currentIndexChanged.connect(self._refresh)
        self.llm_filter.setFixedWidth(130)
        hl.addWidget(QLabel("LLM:"))
        hl.addWidget(self.llm_filter)

        self.fn_filter = QComboBox()
        self.fn_filter.addItem("All Functions", "")
        self.fn_filter.currentIndexChanged.connect(self._refresh)
        self.fn_filter.setFixedWidth(140)
        hl.addWidget(QLabel("Function:"))
        hl.addWidget(self.fn_filter)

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
                background: {BORDER}; width: 6px; margin: 0 1px;
                border-radius: 2px;
            }}
            QSplitter::handle:hover {{
                background: {ACCENT};
            }}
        """)

        # ── LEFT: Category sidebar ──
        left = QWidget()
        left.setMinimumWidth(100)
        left.setStyleSheet(f"background:{DARKER_BG}; border-right:1px solid {BORDER};")
        ll = QVBoxLayout(left)
        ll.setContentsMargins(8, 8, 8, 8)
        ll.setSpacing(6)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search prompts...")
        self.search_input.textChanged.connect(self._refresh)
        ll.addWidget(self.search_input)

        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("Filter by tags (comma)...")
        self.tags_input.textChanged.connect(self._refresh)
        ll.addWidget(self.tags_input)

        ll.addWidget(QLabel("Category:"))
        self.cat_combo = QComboBox()
        self.cat_combo.currentIndexChanged.connect(self._refresh)
        ll.addWidget(self.cat_combo)

        ll.addStretch()

        body.addWidget(left)

        # ── CENTER: Prompt list ──
        center = QWidget()
        cl = QVBoxLayout(center)
        cl.setContentsMargins(8, 8, 8, 8)
        cl.setSpacing(6)

        center_header = QLabel("Prompts")
        center_header.setStyleSheet(f"color:{TEXT_DIM}; font-size:10px; font-weight:700; letter-spacing:1px; text-transform:uppercase;")
        cl.addWidget(center_header)

        self.prompt_list = QListWidget()
        self.prompt_list.currentRowChanged.connect(self._on_prompt_selected)
        self.prompt_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.prompt_list.customContextMenuRequested.connect(self._prompt_context_menu)
        cl.addWidget(self.prompt_list, stretch=1)

        body.addWidget(center)

        # ── RIGHT: Preview & Generator tabs ──
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        self.right_tabs = QTabWidget()
        self.right_tabs.setStyleSheet(f"""
            QTabWidget::pane {{ background:{DARK_BG}; border: none; }}
            QTabBar::tab {{
                background:{DARKER_BG}; color:{TEXT_DIM}; border: none;
                padding: 8px 20px; font-size: 11px; font-weight: 600;
            }}
            QTabBar::tab:selected {{ background:{DARK_BG}; color:{ACCENT}; border-bottom: 2px solid {ACCENT}; }}
            QTabBar::tab:hover:!selected {{ color:{TEXT}; }}
        """)

        # ── Tab 1: Preview ──
        preview_tab = QWidget()
        pt_layout = QVBoxLayout(preview_tab)
        pt_layout.setContentsMargins(8, 8, 8, 8)
        pt_layout.setSpacing(6)

        self.preview_llm_combo = QComboBox()
        self.preview_llm_combo.hide()
        self.preview_llm_combo.currentIndexChanged.connect(self._on_preview_llm_changed)
        pt_layout.addWidget(self.preview_llm_combo)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        pt_layout.addWidget(self.preview, stretch=3)

        self.vars_group = QGroupBox("Variables")
        self.vars_grid = QGridLayout(self.vars_group)
        self.vars_grid.setSpacing(6)
        pt_layout.addWidget(self.vars_group)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        self.generate_btn = QPushButton("Generate")
        self.generate_btn.clicked.connect(self._generate)
        self.generate_btn.setStyleSheet(f"background:{ACCENT}; color:{DARKER_BG}; font-weight:700;")
        btn_row.addWidget(self.generate_btn)

        self.edit_btn = QPushButton("Edit")
        self.edit_btn.setToolTip("Edit this prompt (Ctrl+E)")
        self.edit_btn.clicked.connect(lambda: self._edit_prompt())
        self.edit_btn.setEnabled(False)
        btn_row.addWidget(self.edit_btn)

        self.copy_btn = QPushButton("Copy")
        self.copy_btn.setToolTip("Copy prompt text to clipboard")
        self.copy_btn.clicked.connect(self._copy)
        btn_row.addWidget(self.copy_btn)

        self.fav_btn = QPushButton("☆ Favorite")
        self.fav_btn.setToolTip("Toggle favorite")
        self.fav_btn.clicked.connect(self._toggle_current_fav)
        self.fav_btn.setEnabled(False)
        btn_row.addWidget(self.fav_btn)

        self.export_btn = QPushButton("Export")
        self.export_btn.setToolTip("Export this prompt to a file")
        self.export_btn.clicked.connect(self._export_prompt)
        self.export_btn.setEnabled(False)
        self.bulk_export_btn = QPushButton("Bulk Export")
        self.bulk_export_btn.setToolTip("Export all filtered prompts")
        self.bulk_export_btn.clicked.connect(self._bulk_export)
        btn_row.addWidget(self.bulk_export_btn)
        btn_row.addWidget(self.export_btn)

        pt_layout.addLayout(btn_row)
        self.right_tabs.addTab(preview_tab, "Preview")

        # ── Tab 2: Generator ──
        gen_tab = QWidget()
        gen_layout = QVBoxLayout(gen_tab)
        gen_layout.setContentsMargins(12, 12, 12, 12)
        gen_layout.setSpacing(8)

        gen_layout.addWidget(QLabel("Describe what you want the prompt to do:"))
        self.gen_description = QTextEdit()
        self.gen_description.setPlaceholderText(
            "e.g. Audit a Django REST API for security vulnerabilities and "
            "provide a C4 architecture diagram with remediation steps..."
        )
        self.gen_description.setFixedHeight(100)
        gen_layout.addWidget(self.gen_description)

        sug_row = QHBoxLayout()
        sug_row.setSpacing(6)
        self.gen_level = QComboBox()
        for lk, lv in LEVELS.items():
            self.gen_level.addItem(f"{lv['label']} — {lv['description']}", lk)
        self.gen_level.setCurrentIndex(3)
        sug_row.addWidget(QLabel("Level:"))
        sug_row.addWidget(self.gen_level, stretch=1)
        self.gen_category = QComboBox()
        self.gen_category.addItem("(auto-suggest)", "")
        for c in self.library.categories:
            self.gen_category.addItem(c.name, c.id)
        sug_row.addWidget(QLabel("Category:"))
        sug_row.addWidget(self.gen_category, stretch=1)
        self.gen_function = QComboBox()
        self.gen_function.addItem("(auto-suggest)", "")
        for fn in self.library.functions:
            self.gen_function.addItem(fn.capitalize(), fn)
        sug_row.addWidget(QLabel("Function:"))
        sug_row.addWidget(self.gen_function, stretch=1)
        self.gen_llm = QComboBox()
        for llm in LLM_CHOICES:
            self.gen_llm.addItem(llm.capitalize(), llm)
        sug_row.addWidget(QLabel("LLM:"))
        sug_row.addWidget(self.gen_llm, stretch=1)
        gen_layout.addLayout(sug_row)

        act_row = QHBoxLayout()
        act_row.setSpacing(6)
        suggest_btn = QPushButton("Auto-Suggest")
        suggest_btn.setToolTip("Auto-detect category & function from description")
        suggest_btn.clicked.connect(self._gen_suggest)
        suggest_btn.setStyleSheet(f"background:transparent; color:{TEXT}; border:1px solid {BORDER};")
        act_row.addWidget(suggest_btn)
        act_row.addStretch()
        self.gen_generate_btn = QPushButton("Generate Prompt")
        self.gen_generate_btn.clicked.connect(self._gen_generate)
        self.gen_generate_btn.setStyleSheet(f"background:{ACCENT}; color:{DARKER_BG}; font-weight:700; padding:8px 24px;")
        act_row.addWidget(self.gen_generate_btn)
        self.gen_save_btn = QPushButton("Save to Library")
        self.gen_save_btn.clicked.connect(self._gen_save)
        self.gen_save_btn.setEnabled(False)
        self.gen_save_btn.setStyleSheet(f"background:{GREEN}; color:{DARKER_BG}; font-weight:700;")
        act_row.addWidget(self.gen_save_btn)
        gen_layout.addLayout(act_row)

        self.gen_preview = QTextEdit()
        self.gen_preview.setReadOnly(True)
        self.gen_preview.setPlaceholderText("Generated prompt will appear here...")
        gen_layout.addWidget(self.gen_preview, stretch=1)

        self.right_tabs.addTab(gen_tab, "Generator")
        rl.addWidget(self.right_tabs)
        body.addWidget(right)
        body.setSizes([200, 380, 700])
        content_layout.addWidget(body, stretch=1)

        root.addWidget(content)

        sb = self.statusBar()
        sb.setStyleSheet(f"background:{DARKER_BG}; border-top:1px solid {BORDER}; color:{TEXT_DIM}; font-size:11px; padding:2px 12px;")
        sb.showMessage("Ready")

    # ── Data ──────────────────────────────────────────────────

    # ── Favorites ─────────────────────────────────────────────

    def _migrate_legacy_user_files(self):
        """Non-destructive migration from legacy library_dir user files."""
        legacy_dir = self.library.library_dir
        for name in ("favorites.json", "geometry.json"):
            src = legacy_dir / name
            dst = self.favs_file.parent / name
            try:
                if src.is_file() and not dst.exists():
                    dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            except Exception as exc:
                logger.warning("Failed to migrate legacy %s: %s", name, exc)

    def _load_favorites(self) -> set[str]:
        if self.favs_file.is_file():
            try:
                return set(json.loads(self.favs_file.read_text(encoding="utf-8")))
            except Exception as exc:
                logger.warning("Failed to load favorites: %s", exc)
        return set()

    def _save_favorites(self):
        self.favs_file.write_text(
            json.dumps(sorted(self.favorites), indent=2), encoding="utf-8"
        )

    def _toggle_favorite(self, pid: str):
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

    def _toggle_current_fav(self):
        if self.current_prompt:
            self._toggle_favorite(self.current_prompt.id)

    # ── Geometry Persistence ──────────────────────────────────

    def _restore_geometry(self):
        if self.geo_file.is_file():
            try:
                data = json.loads(self.geo_file.read_text(encoding="utf-8"))
                if "geometry" in data:
                    self.restoreGeometry(bytes(data["geometry"]))
                if "state" in data:
                    self.restoreState(bytes(data["state"]))
            except Exception as exc:
                logger.warning("Failed to restore geometry: %s", exc)

    def _save_geometry(self):
        try:
            qba = self.saveGeometry()
            qbs = self.saveState()
            self.geo_file.write_text(
                json.dumps({
                    "geometry": list(bytes(qba)),
                    "state": list(bytes(qbs)),
                }, indent=2), encoding="utf-8"
            )
        except Exception as exc:
            logger.warning("Failed to save geometry: %s", exc)

    def closeEvent(self, event):
        self._save_geometry()
        super().closeEvent(event)

    def _build_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+N"), self, self._new_prompt)
        QShortcut(QKeySequence("Ctrl+E"), self, self._edit_prompt)
        QShortcut(QKeySequence("Delete"), self, self._delete_prompt)

    # ── File System Watcher ──────────────────────────────────

    def _setup_watcher(self):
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

    def _on_lib_changed(self, path):
        self._debounce_timer.start()

    def _on_lib_refresh(self):
        self.library.reload()
        self._refresh()
        self._setup_watcher()

    # ── Prompt Management ────────────────────────────────────

    def _refresh_after_change(self):
        """Reload the view and (re)install the watcher for fresh libraries."""
        self._refresh()
        self._setup_watcher()

    def _show_error(self, title: str, exc: Exception):
        logger.warning("%s: %s", title, exc)
        QMessageBox.warning(self, title, str(exc))

    def _new_prompt(self):
        dlg = PromptEditor(self.library, None, self)
        dlg.exec()
        self._refresh_after_change()

    def _edit_prompt(self, pid: str | None = None):
        pid = pid or (self.current_prompt.id if self.current_prompt else None)
        if not pid:
            return
        p = self.library.get_prompt(pid)
        if not p:
            return
        dlg = PromptEditor(self.library, p, self)
        dlg.exec()
        self._refresh_after_change()

    def _delete_prompt(self, pid: str | None = None):
        pid = pid or (self.current_prompt.id if self.current_prompt else None)
        if not pid:
            return
        p = self.library.get_prompt(pid)
        if not p:
            return
        ret = QMessageBox.question(
            self, "Delete Prompt",
            f"Delete '{p.title}'?\nThis cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ret == QMessageBox.StandardButton.Yes:
            try:
                self.library.delete_prompt(pid)
            except Exception as exc:
                self._show_error("Delete Error", exc)
                return
            self._refresh_after_change()

    def _duplicate_prompt(self, pid: str | None = None):
        pid = pid or (self.current_prompt.id if self.current_prompt else None)
        if not pid:
            return
        p = self.library.get_prompt(pid)
        if not p:
            return
        new_p = copy.deepcopy(p)
        new_p.id = f"{p.id}_copy"
        new_p.title = f"{p.title} (Copy)"
        try:
            self.library.save_prompt(new_p)
        except Exception as exc:
            self._show_error("Duplicate Error", exc)
            return
        self._refresh_after_change()

    def _prompt_context_menu(self, pos):
        item = self.prompt_list.itemAt(pos)
        if not item:
            return
        pid = item.data(Qt.ItemDataRole.UserRole)
        if not pid:
            return
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER}; border-radius:4px; padding:4px; }}
            QMenu::item {{ padding:6px 24px; border-radius:3px; }}
            QMenu::item:selected {{ background:{ACCENT}; color:{DARKER_BG}; }}
        """)
        edit_action = menu.addAction("Edit")
        dup_action = menu.addAction("Duplicate")
        del_action = menu.addAction("Delete")
        fav_action = menu.addAction("Toggle Favorite")
        menu.addSeparator()
        open_folder_action = menu.addAction("Open Containing Folder")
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

    def _open_containing_folder(self, pid: str | None = None):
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
            QMessageBox.warning(self, "Open Folder", "Unsafe prompt path; cannot open folder.")
            return
        if path.is_file():
            _open_path_in_file_manager(path.resolve())

    def _show_about(self):
        QMessageBox.about(
            self, "About PromptForge",
            f"<h3>PromptForge v{__version__}</h3>"
            "<p>Professional Prompt Engineering Toolkit</p>"
            "<p>Browse, filter, edit, and generate AI prompts "
            "by category, function, and LLM.</p>"
            "<hr>"
            f"<p><b>PySide6</b> GUI with dark theme, "
            f"in-app editor, favorites, export.</p>"
            f"<p><b>promptforge</b> CLI with rich output.</p>"
            f"<p>Library: JSON-based, version-controllable.</p>"
        )

    def _bulk_export(self):
        prompts = self.current_prompts
        if not prompts:
            QMessageBox.information(self, "Nothing to Export", "No prompts match the current filters.")
            return
        path = QFileDialog.getExistingDirectory(self, "Export all prompts to...")
        if not path:
            return
        try:
            count = self.library.export_prompts(prompts, Path(path))
        except Exception as exc:
            self._show_error("Export Error", exc)
            return
        QMessageBox.information(
            self, "Export Complete",
            f"Exported {count} prompt files to:\n{path}"
        )

    def _export_prompt(self):
        p = self.current_prompt
        if not p:
            return
        variant = p.variants.get(self.current_preview_llm) or p.best_variant(self.current_llm or None)
        if not variant:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Prompt", f"{p.id}_{variant.llm}.md",
            "Markdown (*.md);;Text (*.txt);;All (*)"
        )
        if not path:
            return
        content = f"# {p.title} ({variant.llm})\n\n"
        if p.description:
            content += f"> {p.description}\n\n"
        content += variant.prompt
        if p.expected_result:
            content += f"\n\n---\n## Expected Result\n{p.expected_result}"
        try:
            Path(path).write_text(content, encoding="utf-8")
            self.export_btn.setText("Exported!")
            QTimer.singleShot(1500, lambda: self.export_btn.setText("Export"))
        except Exception as e:
            QMessageBox.warning(self, "Export Error", str(e))

    # ── Data ──────────────────────────────────────────────────

    def _refresh(self):
        # Clear stale preview state but keep user values scoped to their prompt.
        self._stash_current_var_values()
        self._clear_vars()
        self.current_prompt = None
        self.current_preview_llm = ""
        self.preview.clear()
        self.preview_llm_combo.hide()
        self.generate_btn.setEnabled(False)
        self.edit_btn.setEnabled(False)
        self.copy_btn.setEnabled(False)
        self.fav_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.fav_btn.setText("☆ Favorite")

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

    def _populate_prompt_list(self):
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
            subtitle = f"{cat}  ·  {llm_count} LLMs"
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

    def _update_stats(self):
        s = self.library.stats()
        errs = getattr(self.library, '_load_errors', [])
        parts = [
            f"◆ {s['total_prompts']} prompts",
            f"{s['total_variants']} variants",
            f"{s['categories']} categories",
            f"{s['llms']} LLMs",
        ]
        color = RED if errs else TEXT_DIM
        if errs:
            parts.append(f"⚠ {len(errs)} load error(s)")
        self.statusBar().setStyleSheet(
            f"background:{DARKER_BG}; border-top:1px solid {BORDER}; color:{color}; font-size:11px; padding:2px 12px;"
        )
        self.statusBar().showMessage("  ·  ".join(parts))
        # Update category combo
        self.cat_combo.blockSignals(True)
        current_cat = self.cat_combo.currentData()
        self.cat_combo.clear()
        self.cat_combo.addItem("All Categories", "")
        for c in self.library.categories:
            label = f"{c.icon} {c.name}" if c.icon else c.name
            self.cat_combo.addItem(label, c.id)
        idx = self.cat_combo.findData(current_cat)
        if idx >= 0:
            self.cat_combo.setCurrentIndex(idx)
        self.cat_combo.blockSignals(False)
        # Update function filter
        self.fn_filter.blockSignals(True)
        current_fn = self.fn_filter.currentData()
        self.fn_filter.clear()
        self.fn_filter.addItem("All Functions", "")
        for fn in self.library.functions:
            self.fn_filter.addItem(fn.capitalize(), fn)
        idx = self.fn_filter.findData(current_fn)
        if idx >= 0:
            self.fn_filter.setCurrentIndex(idx)
        self.fn_filter.blockSignals(False)

    def _on_prompt_selected(self, row):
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
        self.generate_btn.setEnabled(True)
        self.edit_btn.setEnabled(True)
        self.copy_btn.setEnabled(True)
        self.fav_btn.setEnabled(True)
        self.export_btn.setEnabled(True)
        is_fav = p.id in self.favorites
        self.fav_btn.setText("★ Unfavorite" if is_fav else "☆ Favorite")

    def _show_variant(self, llm_key: str):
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

    def _on_preview_llm_changed(self, idx):
        llm = self.preview_llm_combo.currentData()
        if llm and self.current_prompt:
            self._show_variant(llm)
            self._refresh_vars()

    def _refresh_vars(self):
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
                lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:11px;")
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
            no_vars = QLabel("No variables required")
            no_vars.setStyleSheet(f"color:{TEXT_MUTED}; font-size:11px; padding:4px 0;")
            self.vars_grid.addWidget(no_vars, 0, 0, 1, 2)
            self.var_inputs["_nolabel"] = no_vars

    def _stash_current_var_values(self):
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

    def _clear_vars(self):
        for var, w in self.var_inputs.items():
            if isinstance(w, QLineEdit):
                self._saved_var_values[var] = w.text()
        self.var_inputs = {}
        while self.vars_grid.count():
            item = self.vars_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _gather_values(self) -> dict[str, str]:
        values = {}
        for var, widget in self.var_inputs.items():
            if var == "_nolabel":
                continue
            if isinstance(widget, QLineEdit):
                val = widget.text().strip()
                if val:
                    values[var] = val
        return values

    def _generate(self):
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
            self.statusBar().showMessage("Unresolved variables: " + ", ".join(unresolved))
        else:
            self.statusBar().showMessage("Generated prompt ready")

    def _copy(self):
        text = self.preview.toPlainText()
        if not text:
            return
        QApplication.clipboard().setText(text)
        self.copy_btn.setText("Copied!")
        QTimer.singleShot(1500, lambda: self.copy_btn.setText("Copy"))

    # ── Generator Tab ─────────────────────────────────────────

    def _gen_suggest(self):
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

    def _gen_generate(self):
        desc = self.gen_description.toPlainText().strip()
        if not desc:
            QMessageBox.information(self, "Input Needed", "Please describe what you want the prompt to do.")
            return
        level = self.gen_level.currentData()
        cat = self.gen_category.currentData() or None
        fn = self.gen_function.currentData() or None
        llm = self.gen_llm.currentData()
        try:
            self._generated = generate(desc, level=level, category=cat, function=fn, llm=llm)
            self.gen_preview.setPlainText(self._generated.prompt)
            self.gen_save_btn.setEnabled(True)
            self.right_tabs.setTabText(1, f"Generator · {self._generated.id}")
            self.statusBar().showMessage(
                f"Generated: {self._generated.title} ({self._generated.level}, {self._generated.category})"
            )
        except Exception as e:
            QMessageBox.warning(self, "Generation Error", str(e))
            logger.exception("Prompt generation failed")

    def _gen_save(self):
        if not hasattr(self, '_generated') or not self._generated:
            return
        try:
            path = self._generated.save_to_library(self.library.library_dir)
            self.gen_save_btn.setEnabled(False)
            self.gen_save_btn.setText("Saved!")
            self.right_tabs.setTabText(1, "Generator")
            self.library.reload()
            self._refresh_after_change()
            self.statusBar().showMessage(f"Saved to library: {path.name}")
            QTimer.singleShot(2000, lambda: self.gen_save_btn.setText("Save to Library"))
        except Exception as e:
            QMessageBox.warning(self, "Save Error", str(e))
            logger.exception("Failed to save generated prompt")


# ── Entry ─────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(13, 17, 23))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(230, 237, 243))
    app.setPalette(palette)

    font = QFont("Segoe UI", 9)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    win = PromptForgeGUI()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
