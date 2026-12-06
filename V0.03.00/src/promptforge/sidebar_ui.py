"""Sidebar UI mixin (incremental extraction)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from PySide6.QtWidgets import QComboBox, QFrame, QLabel, QListWidget, QMainWindow, QSplitter, QVBoxLayout

from promptforge.i18n import get_language
from promptforge.ui_layout import SIDEBAR_MAX_W, SIDEBAR_MIN_W

if TYPE_CHECKING:
    class _SidebarHost(QMainWindow):
        _pal: Any
        def _style_section_label(self, lbl: Any) -> None: ...
        def _style_meta_label(self, lbl: Any) -> None: ...
        def _on_category_combo_changed(self, _index: int) -> None: ...
        def _on_category_list_changed(self, row: int) -> None: ...
else:
    class _SidebarHost:
        pass


class SidebarUIMixin(_SidebarHost):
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
