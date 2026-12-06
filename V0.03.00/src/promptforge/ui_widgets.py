"""Reusable Qt widgets/delegates (incremental extraction)."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import QStyle, QStyledItemDelegate

from promptforge.design import FONT_FAMILY_QT, FONT_SIZE


class PromptItemDelegate(QStyledItemDelegate):
    """Custom delegate that renders two-line prompt items with selection highlighting."""

    def __init__(self, pal: Any, parent: Any = None) -> None:
        super().__init__(parent)
        self._pal = pal

    def paint(self, painter: Any, option: Any, index: Any) -> None:
        pal = self._pal
        painter.save()
        # Selection background
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, QColor(pal.accent))
            title_color = QColor(pal.darker_bg)
            subtitle_color = QColor(pal.darker_bg)
            subtitle_color.setAlpha(180)
        elif option.state & QStyle.StateFlag.State_MouseOver:
            hover = QColor(pal.accent)
            hover.setAlpha(0x33)
            painter.fillRect(option.rect, hover)
            title_color = QColor(pal.accent)
            subtitle_color = QColor(pal.text_dim)
        else:
            title_color = QColor(pal.text)
            subtitle_color = QColor(pal.text_muted)

        data = index.data(Qt.ItemDataRole.UserRole + 1)
        if not data:
            painter.restore()
            super().paint(painter, option, index)
            return

        title, subtitle, tooltip = data
        rect = option.rect.adjusted(10, 6, -10, -6)
        title_font = QFont(FONT_FAMILY_QT, FONT_SIZE["list_title"], QFont.Weight.Bold)
        subtitle_font = QFont(FONT_FAMILY_QT, FONT_SIZE["list_subtitle"])

        painter.setFont(title_font)
        title_rect = QRect(rect.x(), rect.y(), rect.width(), 22)
        painter.setPen(title_color)
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)

        painter.setFont(subtitle_font)
        sub_rect = QRect(rect.x(), rect.y() + 20, rect.width(), 16)
        painter.setPen(subtitle_color)
        painter.drawText(sub_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, subtitle)

        painter.restore()

    def sizeHint(self, option: Any, index: Any) -> Any:
        return QSize(200, 46)
