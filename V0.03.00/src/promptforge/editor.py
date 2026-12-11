"""PromptForge — Prompt Editor Dialog."""

from __future__ import annotations

import hashlib
import logging
import re
from typing import Any

from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from promptforge.core.library import (
    PromptLibrary,
    PromptValidationError,
    _slugify,
    _strip_accents,
    _validate_slug,
)
from promptforge.core.models import FUNCTION_CHOICES, LLM_CHOICES, LLMVariant, Prompt
from promptforge.design import base_stylesheet, get_theme
from promptforge.design import palette as design_palette
from promptforge.i18n import t


class PromptEditor(QDialog):
    def __init__(self, library: PromptLibrary, prompt: Prompt | None = None, parent: Any = None) -> None:
        super().__init__(parent)
        self.library = library
        self.prompt = prompt
        self._dirty = False
        self._base_title = t("editor.title.edit") if prompt else t("editor.title.new")
        self.setWindowTitle(self._base_title)
        self.resize(640, 620)
        self.setMinimumSize(560, 460)
        pal = self._pal = design_palette(get_theme())
        # Single source of truth: the shared design-system stylesheet. The
        # editor no longer re-declares per-widget rules (which used to drift
        # from the main window). Only the primary save button keeps a local
        # accent override, applied below.
        self.setStyleSheet(base_stylesheet(pal))

        self._build_ui()
        self._populate()
        # Ensure category input visibility matches current combo state (important
        # for empty libraries where only "New Category..." exists).
        self._on_cat_changed(self.cat_combo.currentIndex())
        # New prompt: start with one editable variant to avoid silent data loss.
        if not self.prompt and not self._variant_data:
            self._variant_data.append({"llm": LLM_CHOICES[0], "prompt": "", "notes": "", "system_prompt": "", "name": ""})
            self._refresh_variant_list(select_row=0)
        self._connect_dirty_signals()
        self._dirty = False
        self._update_title()
        QShortcut(QKeySequence("Ctrl+S"), self, self._save)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        scroll.setWidget(content)
        outer.addWidget(scroll, stretch=1)

        # ── Metadata form ──
        meta_group = QGroupBox(t("editor.metadata"))
        meta_form = QFormLayout(meta_group)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText(t("editor.ph.title"))
        self.title_edit.returnPressed.connect(self._save)
        meta_form.addRow(t("editor.field.title"), self.title_edit)

        self.id_edit = QLineEdit()
        self.id_edit.setPlaceholderText(t("editor.ph.id"))
        meta_form.addRow(t("editor.field.id"), self.id_edit)
        self._id_manually_edited = False
        self.id_edit.textEdited.connect(lambda: setattr(self, '_id_manually_edited', True))
        self.title_edit.textChanged.connect(self._auto_id)

        self.cat_combo = QComboBox()
        for c in self.library.categories:
            self.cat_combo.addItem(c.name, c.id)
        self.cat_combo.addItem(t("editor.new_category"), "__new__")
        self.cat_combo.currentIndexChanged.connect(self._on_cat_changed)
        meta_form.addRow(t("editor.field.category"), self.cat_combo)

        self.new_cat_edit = QLineEdit()
        self.new_cat_edit.setPlaceholderText(t("editor.ph.new_category"))
        self.new_cat_edit.hide()
        meta_form.addRow(self.new_cat_edit)

        self.fn_combo = QComboBox()
        known_fns = ["general", *FUNCTION_CHOICES]
        known_fns.extend(
            fn for fn in self.library.functions
            if fn and fn != "general" and fn not in known_fns
        )
        for fn in dict.fromkeys(known_fns):
            self.fn_combo.addItem(t("editor.general") if fn == "general" else fn.capitalize(), fn)
        meta_form.addRow(t("editor.field.function"), self.fn_combo)

        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText(t("editor.ph.description"))
        meta_form.addRow(t("editor.field.description"), self.desc_edit)

        self.context_edit = QTextEdit()
        self.context_edit.setMaximumHeight(60)
        self.context_edit.setPlaceholderText(t("editor.ph.context"))
        meta_form.addRow(t("editor.field.context"), self.context_edit)

        self.source_edit = QLineEdit()
        self.source_edit.setPlaceholderText(t("editor.ph.source"))
        meta_form.addRow(t("editor.field.source"), self.source_edit)

        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText(t("editor.ph.tags"))
        meta_form.addRow(t("editor.field.tags"), self.tags_edit)

        self.expected_edit = QTextEdit()
        self.expected_edit.setMaximumHeight(80)
        self.expected_edit.setPlaceholderText(t("editor.ph.expected"))
        meta_form.addRow(t("editor.field.expected"), self.expected_edit)

        layout.addWidget(meta_group)

        # ── LLM Variants ──
        variants_group = QGroupBox(t("editor.variants"))
        variants_layout = QVBoxLayout(variants_group)

        variant_toolbar = QHBoxLayout()
        self.variant_list = QListWidget()
        self.variant_list.setFixedHeight(80)
        self.variant_list.setAccessibleName(t("editor.variants"))
        self.variant_list.currentRowChanged.connect(self._on_variant_selected)
        variant_toolbar.addWidget(self.variant_list, stretch=1)

        vbtn_col = QVBoxLayout()
        self.add_var_btn = QPushButton(t("editor.add"))
        self.add_var_btn.clicked.connect(self._add_variant)
        self.add_var_btn.setAccessibleName(t("editor.add"))
        self.rename_var_btn = QPushButton(t("editor.rename"))
        self.rename_var_btn.clicked.connect(self._rename_variant)
        self.rename_var_btn.setAccessibleName(t("editor.rename"))
        self.rename_var_btn.setToolTip(t("editor.rename"))
        self.up_var_btn = QPushButton(t("editor.move_up"))
        self.up_var_btn.clicked.connect(self._move_variant_up)
        self.up_var_btn.setAccessibleName(t("editor.move_up"))
        self.down_var_btn = QPushButton(t("editor.move_down"))
        self.down_var_btn.clicked.connect(self._move_variant_down)
        self.down_var_btn.setAccessibleName(t("editor.move_down"))
        self.del_var_btn = QPushButton(t("editor.remove"))
        self.del_var_btn.clicked.connect(self._remove_variant)
        self.del_var_btn.setEnabled(False)
        self.del_var_btn.setAccessibleName(t("editor.remove"))
        vbtn_col.addWidget(self.add_var_btn)
        vbtn_col.addWidget(self.rename_var_btn)
        vbtn_col.addWidget(self.up_var_btn)
        vbtn_col.addWidget(self.down_var_btn)
        vbtn_col.addWidget(self.del_var_btn)
        vbtn_col.addStretch()
        variant_toolbar.addLayout(vbtn_col)
        variants_layout.addLayout(variant_toolbar)

        self.variant_status = QLabel("")
        self.variant_status.setWordWrap(True)
        self.variant_status.setStyleSheet("color: #7fbf7f; font-size: 11px;")
        variants_layout.addWidget(self.variant_status)

        self.llm_combo = QComboBox()
        for llm in LLM_CHOICES:
            self.llm_combo.addItem(llm.capitalize(), llm)
        self.llm_combo.currentIndexChanged.connect(self._on_variant_llm_changed)
        variants_layout.addWidget(QLabel(t("editor.field.llm")))
        variants_layout.addWidget(self.llm_combo)

        self.var_name = QLineEdit()
        self.var_name.setPlaceholderText(t("editor.ph.variant_name"))
        variants_layout.addWidget(QLabel(t("editor.field.variant_name")))
        variants_layout.addWidget(self.var_name)

        self.var_prompt = QTextEdit()
        self.var_prompt.setPlaceholderText(t("editor.ph.prompt"))
        variants_layout.addWidget(QLabel(t("editor.field.prompt")))
        variants_layout.addWidget(self.var_prompt, stretch=1)

        self.var_notes = QLineEdit()
        self.var_notes.setPlaceholderText(t("editor.ph.notes"))
        variants_layout.addWidget(QLabel(t("editor.field.notes")))
        variants_layout.addWidget(self.var_notes)

        self.var_system_prompt = QTextEdit()
        self.var_system_prompt.setMaximumHeight(60)
        self.var_system_prompt.setPlaceholderText(t("editor.ph.system_prompt"))
        variants_layout.addWidget(QLabel(t("editor.field.system_prompt")))
        variants_layout.addWidget(self.var_system_prompt)

        layout.addWidget(variants_group, stretch=1)

        # ── Buttons ──
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.cancel_btn = QPushButton(t("editor.cancel"))
        self.cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(self.cancel_btn)
        self.save_btn = QPushButton(t("editor.save"))
        self.save_btn.clicked.connect(self._save)
        self.save_btn.setDefault(True)
        self.save_btn.setStyleSheet(f"background:{self._pal.accent}; color:{self._pal.darker_bg}; font-weight:700;")
        btn_row.addWidget(self.save_btn)
        outer.addLayout(btn_row)

        self._variant_data: list[dict[str, Any]] = []
        # Explicit index of the variant currently shown in the editor widgets.
        # We cannot rely on variant_list.currentRow() after a clear(), and the
        # rowChanged signal already exposes the *new* row when it fires.
        self._current_variant_row = -1
        self._setup_tab_order()

    def _setup_tab_order(self) -> None:
        try:
            from PySide6.QtCore import Qt
            for w in [self.title_edit, self.id_edit, self.cat_combo, self.new_cat_edit, self.fn_combo,
                      self.desc_edit, self.context_edit, self.source_edit, self.tags_edit, self.expected_edit,
                      self.variant_list, self.add_var_btn, self.rename_var_btn, self.up_var_btn, self.down_var_btn,
                      self.del_var_btn, self.llm_combo, self.var_prompt, self.var_notes,
                      self.var_system_prompt, self.cancel_btn, self.save_btn]:
                if hasattr(w, "setFocusPolicy"):
                    w.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        except Exception:
            logging.getLogger(__name__).debug("Editor focus policy setup skipped (best-effort)", exc_info=True)
        try:
            from PySide6.QtWidgets import QWidget
            QWidget.setTabOrder(self.title_edit, self.id_edit)
            QWidget.setTabOrder(self.id_edit, self.cat_combo)
            QWidget.setTabOrder(self.cat_combo, self.new_cat_edit)
            QWidget.setTabOrder(self.new_cat_edit, self.fn_combo)
            QWidget.setTabOrder(self.fn_combo, self.desc_edit)
            QWidget.setTabOrder(self.desc_edit, self.context_edit)
            QWidget.setTabOrder(self.context_edit, self.source_edit)
            QWidget.setTabOrder(self.source_edit, self.tags_edit)
            QWidget.setTabOrder(self.tags_edit, self.expected_edit)
            QWidget.setTabOrder(self.expected_edit, self.variant_list)
            QWidget.setTabOrder(self.variant_list, self.add_var_btn)
            QWidget.setTabOrder(self.add_var_btn, self.rename_var_btn)
            QWidget.setTabOrder(self.rename_var_btn, self.up_var_btn)
            QWidget.setTabOrder(self.up_var_btn, self.down_var_btn)
            QWidget.setTabOrder(self.down_var_btn, self.del_var_btn)
            QWidget.setTabOrder(self.del_var_btn, self.llm_combo)
            QWidget.setTabOrder(self.llm_combo, self.var_prompt)
            QWidget.setTabOrder(self.var_prompt, self.var_notes)
            QWidget.setTabOrder(self.var_notes, self.var_system_prompt)
            QWidget.setTabOrder(self.var_system_prompt, self.cancel_btn)
            QWidget.setTabOrder(self.cancel_btn, self.save_btn)
        except Exception:
            logging.getLogger(__name__).debug("Editor tab order setup skipped (best-effort)", exc_info=True)
        # keyboard actions for variant list
        try:
            from PySide6.QtGui import QKeySequence, QShortcut
            QShortcut(QKeySequence("Delete"), self.variant_list, self._remove_variant)
            QShortcut(QKeySequence("F2"), self.variant_list, self._rename_variant)
            QShortcut(QKeySequence("Ctrl+Up"), self.variant_list, self._move_variant_up)
            QShortcut(QKeySequence("Ctrl+Down"), self.variant_list, self._move_variant_down)
            QShortcut(QKeySequence("Alt+Up"), self.variant_list, self._move_variant_up)
            QShortcut(QKeySequence("Alt+Down"), self.variant_list, self._move_variant_down)
        except Exception:
            logging.getLogger(__name__).debug("Editor shortcut setup skipped (best-effort)", exc_info=True)

    def _connect_dirty_signals(self) -> None:
        for name in ('title_edit', 'id_edit', 'new_cat_edit', 'desc_edit', 'source_edit', 'tags_edit', 'var_notes', 'var_name'):
            w = getattr(self, name, None)
            if w is not None:
                w.textChanged.connect(self._mark_dirty)
        for name in ('context_edit', 'expected_edit', 'var_prompt', 'var_system_prompt'):
            w = getattr(self, name, None)
            if w is not None:
                w.textChanged.connect(self._mark_dirty)
        for name in ('cat_combo', 'fn_combo', 'llm_combo'):
            w = getattr(self, name, None)
            if w is not None:
                w.currentIndexChanged.connect(self._mark_dirty)

    def _mark_dirty(self, *_args: object) -> None:
        if not getattr(self, '_dirty', False):
            self._dirty = True
            self._update_title()
        if hasattr(self, "variant_status") and getattr(self, "_current_variant_row", -1) >= 0:
            try:
                # keep list label live when name is edited
                row = self._current_variant_row
                item = self.variant_list.item(row)
                if item is not None and 0 <= row < len(self._variant_data):
                    vd = self._variant_data[row]
                    name = self.var_name.text().strip() if hasattr(self, "var_name") else vd.get("name", "")
                    base = name or vd.get("llm", "").capitalize()
                    llm = vd.get("llm", "").capitalize()
                    label = base if base.lower() == llm.lower() else f"{base} ({llm})"
                    if row == self._current_variant_row:
                        label = f"{label}  V"
                    item.setText(label)
                if self._current_variant_dirty():
                    llm = (self.llm_combo.currentData() or "")
                    if llm:
                        self.variant_status.setText(t("editor.variant_active").format(llm=llm.capitalize()) + " - " + t("editor.unsaved_changes"))
            except Exception:
                logging.getLogger(__name__).debug("Variant label/status refresh skipped (best-effort)", exc_info=True)

    def _update_title(self) -> None:
        base = getattr(self, '_base_title', self.windowTitle().rstrip(' *'))
        self.setWindowTitle(base + (' *' if getattr(self, '_dirty', False) else ''))

    def _confirm_discard_if_dirty(self) -> bool:
        if not getattr(self, "_dirty", False):
            return True
        # Avoid blocking headless/programmatic contexts (tests, automation).
        if not self.isVisible():
            return True
        # Offscreen/headless Qt (CI/tests): never block on modal confirmation.
        try:
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            platform_name = ""
            if app is not None:
                platform_name = str(getattr(app, "platformName", lambda: "")()).lower()
            if platform_name in {"offscreen", "minimal", "vnc"}:
                return True
        except Exception:
            logging.getLogger(__name__).debug("Headless platform detection failed; falling back to confirmation dialog", exc_info=True)
        ret = QMessageBox.question(
            self,
            t("editor.unsaved_changes_title"),
            t("editor.unsaved_changes_discard"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        return ret == QMessageBox.StandardButton.Yes

    def reject(self) -> None:
        if self._confirm_discard_if_dirty():
            super().reject()

    def _populate(self) -> None:
        if not self.prompt:
            return
        p = self.prompt
        # Existing prompts keep their ID: editing the title must not rename files.
        self._id_manually_edited = True
        self.title_edit.setText(p.title)
        self.id_edit.setText(p.id)
        self.desc_edit.setText(p.description)
        self.context_edit.setPlainText(p.context)
        self.source_edit.setText(p.source)
        self.tags_edit.setText(", ".join(p.tags))
        self.expected_edit.setPlainText(p.expected_result)

        idx = self.cat_combo.findData(p.category)
        if idx >= 0:
            self.cat_combo.setCurrentIndex(idx)
        idx = self.fn_combo.findData(p.function)
        if idx >= 0:
            self.fn_combo.setCurrentIndex(idx)
        elif p.function:
            # Preserve values that are not part of FUNCTION_CHOICES or the library.
            self.fn_combo.addItem(p.function.capitalize(), p.function)
            self.fn_combo.setCurrentIndex(self.fn_combo.count() - 1)

        for _llm_key, v in p.variants.items():
            self._variant_data.append({
                "llm": v.llm,
                "prompt": v.prompt,
                "notes": v.notes,
                "system_prompt": v.system_prompt,
                "name": getattr(v, "name", ""),
            })
        self._refresh_variant_list()

    def _auto_id(self, text: Any) -> None:
        if self._id_manually_edited:
            return
        pid = _strip_accents(text).lower()
        pid = re.sub(r"[^a-z0-9_]+", "_", pid).strip("_")
        if not pid:
            pid = f"prompt_{hashlib.sha256(text.encode('utf-8')).hexdigest()[:8]}"
        self.id_edit.setText(pid)

    def _on_cat_changed(self, idx: Any) -> None:
        is_new = self.cat_combo.currentData() == "__new__"
        self.new_cat_edit.setVisible(is_new)

    def _refresh_variant_list(self, select_row: int | None = None) -> None:
        """Rebuild the list and re-select a variant without losing widget edits.

        ``select_row`` defaults to the variant currently shown. The selection is
        restored before signals are unblocked, then the widgets are repopulated
        explicitly so no stale text is left behind.
        """
        target = self._current_variant_row if select_row is None else select_row

        self.variant_list.blockSignals(True)
        self.variant_list.clear()
        for i, vd in enumerate(self._variant_data):
            base = (vd.get("name") or "").strip() or vd["llm"].capitalize()
            llm = vd["llm"].capitalize()
            label = base if base.lower() == llm.lower() else f"{base} ({llm})"
            if i == target:
                label = f"{label}  ✓"
            item = QListWidgetItem(label)
            self.variant_list.addItem(item)

        if not self._variant_data:
            self.variant_list.blockSignals(False)
            self._current_variant_row = -1
            self.llm_combo.setEnabled(False)
            self.var_prompt.setPlainText("")
            self.var_prompt.setEnabled(False)
            self.var_notes.setText("")
            self.var_notes.setEnabled(False)
            self.var_system_prompt.setPlainText("")
            self.var_system_prompt.setEnabled(False)
            if hasattr(self, "var_name"):
                self.var_name.setText("")
                self.var_name.setEnabled(False)
            self.del_var_btn.setEnabled(False)
            if hasattr(self, "up_var_btn"):
                self.up_var_btn.setEnabled(False)
            if hasattr(self, "down_var_btn"):
                self.down_var_btn.setEnabled(False)
            return

        if target < 0 or target >= len(self._variant_data):
            target = 0
        self.variant_list.setCurrentRow(target)
        self.variant_list.blockSignals(False)
        self._current_variant_row = target
        self._load_variant(target)

    def _load_variant(self, row: int) -> None:
        """Show variant ``row`` in the editor widgets."""
        self.del_var_btn.setEnabled(row >= 0 and len(self._variant_data) > 1)
        if hasattr(self, "rename_var_btn"):
            self.rename_var_btn.setEnabled(row >= 0)
        if hasattr(self, "up_var_btn"):
            self.up_var_btn.setEnabled(row > 0)
        if hasattr(self, "down_var_btn"):
            self.down_var_btn.setEnabled(0 <= row < len(self._variant_data) - 1)
        if row < 0 or row >= len(self._variant_data):
            self._current_variant_row = -1
            self.var_prompt.setPlainText("")
            self.var_prompt.setEnabled(False)
            return
        vd = self._variant_data[row]
        self.llm_combo.setEnabled(True)
        self.llm_combo.blockSignals(True)
        idx = self.llm_combo.findData(vd["llm"])
        if idx >= 0:
            self.llm_combo.setCurrentIndex(idx)
        self.llm_combo.blockSignals(False)
        self.var_prompt.setPlainText(vd["prompt"])
        self.var_notes.setText(vd.get("notes", ""))
        self.var_system_prompt.setPlainText(vd.get("system_prompt", ""))
        if hasattr(self, "var_name"):
            self.var_name.setText(vd.get("name", ""))
            self.var_name.setEnabled(True)
        self.var_prompt.setEnabled(True)
        self.var_notes.setEnabled(True)
        self.var_system_prompt.setEnabled(True)
        if hasattr(self, "variant_status"):
            self.variant_status.setText(t("editor.variant_active").format(llm=vd["llm"].capitalize()))

    def _current_variant_dirty(self) -> bool:
        row = self._current_variant_row
        if row < 0 or row >= len(self._variant_data):
            return False
        vd = self._variant_data[row]
        return (
            self.var_prompt.toPlainText() != vd.get("prompt", "")
            or self.var_notes.text() != vd.get("notes", "")
            or self.var_system_prompt.toPlainText() != vd.get("system_prompt", "")
            or (self.llm_combo.currentData() or "") != vd.get("llm", "")
            or (self.var_name.text() if hasattr(self, "var_name") else "") != vd.get("name", "")
        )

    def _on_variant_selected(self, row: Any) -> None:
        # The rowChanged signal exposes the NEW row, so save the widgets against
        # the previously displayed row (tracked explicitly) before switching.
        if row == self._current_variant_row:
            return
        if self._current_variant_dirty():
            # Offscreen/headless: keep safe default (save) to avoid modal hangs.
            try:
                from PySide6.QtWidgets import QApplication
                app = QApplication.instance()
                platform = str(getattr(app, "platformName", lambda: "")()).lower() if app is not None else ""
            except Exception:
                platform = ""
            if (not self.isVisible()) or platform in {"offscreen", "minimal", "vnc"}:
                self._save_current_variant()
            else:
                msg = QMessageBox(self)
                msg.setWindowTitle(t("editor.unsaved_variant_title"))
                msg.setText(t("editor.unsaved_variant_body"))
                save_btn = msg.addButton(t("editor.save_variant"), QMessageBox.ButtonRole.AcceptRole)
                discard_btn = msg.addButton(t("editor.discard_variant"), QMessageBox.ButtonRole.DestructiveRole)
                cancel_btn = msg.addButton(t("editor.cancel"), QMessageBox.ButtonRole.RejectRole)
                msg.setDefaultButton(save_btn)
                msg.exec()
                clicked = msg.clickedButton()
                if clicked == cancel_btn:
                    # Revert selection without re-triggering logic.
                    self.variant_list.blockSignals(True)
                    self.variant_list.setCurrentRow(self._current_variant_row)
                    self.variant_list.blockSignals(False)
                    return
                if clicked == save_btn:
                    self._save_current_variant()
                # discard: do not save current widgets
                _ = discard_btn
        else:
            self._save_current_variant()
        self._current_variant_row = row
        self._load_variant(row)

    def _add_variant(self) -> None:
        # Save current variant data before switching
        self._save_current_variant()
        used = set(v["llm"] for v in self._variant_data)
        available = [llm for llm in LLM_CHOICES if llm not in used]
        if not available:
            QMessageBox.information(self, t("editor.info.all_llms"), t("editor.info.all_llms_body"))
            return
        llm = available[0]
        self._variant_data.append({"llm": llm, "prompt": "", "notes": "", "system_prompt": "", "name": ""})
        self._refresh_variant_list(select_row=len(self._variant_data) - 1)
        if hasattr(self, "variant_status"):
            self.variant_status.setText(t("editor.variant_added").format(llm=llm.capitalize()))

    def _on_variant_llm_changed(self, idx: Any) -> None:
        """Validate LLM uniqueness when the variant LLM combo changes."""
        row = self._current_variant_row
        if row < 0 or row >= len(self._variant_data):
            return
        new_llm = self.llm_combo.currentData()
        if not new_llm:
            return
        for i, vd in enumerate(self._variant_data):
            if i != row and vd["llm"] == new_llm:
                QMessageBox.warning(self, t("editor.error.duplicate_llm"),
                                    t("editor.error.duplicate_llm_body").format(llm=new_llm.capitalize()))
                # Revert
                self.llm_combo.blockSignals(True)
                idx2 = self.llm_combo.findData(self._variant_data[row]["llm"])
                if idx2 >= 0:
                    self.llm_combo.setCurrentIndex(idx2)
                self.llm_combo.blockSignals(False)
                return
        self._save_current_variant()
        self._variant_data[row]["llm"] = new_llm
        self._refresh_variant_list(select_row=row)

    def _save_current_variant(self) -> None:
        row = self._current_variant_row
        if row < 0 or row >= len(self._variant_data):
            return
        self._variant_data[row]["prompt"] = self.var_prompt.toPlainText()
        self._variant_data[row]["notes"] = self.var_notes.text()
        self._variant_data[row]["system_prompt"] = self.var_system_prompt.toPlainText()
        if hasattr(self, "var_name"):
            self._variant_data[row]["name"] = self.var_name.text().strip()
        # keep list label in sync with name/llm without resetting selection
        item = self.variant_list.item(row)
        if item is not None:
            vd = self._variant_data[row]
            base = (vd.get("name") or "").strip() or vd["llm"].capitalize()
            llm = vd["llm"].capitalize()
            label = base if base.lower() == llm.lower() else f"{base} ({llm})"
            if row == self._current_variant_row:
                label = f"{label}  V"
            item.setText(label)

    def _rename_variant(self) -> None:
        row = self._current_variant_row
        if row < 0 or row >= len(self._variant_data):
            return
        # Focus the name field (PR18 provides persisted name).
        if hasattr(self, "var_name") and self.var_name.isEnabled():
            self.var_name.setFocus()
            self.var_name.selectAll()
        if hasattr(self, "variant_status"):
            llm = (self.llm_combo.currentData() or "").capitalize()
            self.variant_status.setText(t("editor.variant_active").format(llm=llm))

    def _remove_variant(self) -> None:
        row = self._current_variant_row
        if row < 0 or len(self._variant_data) <= 1:
            return
        # Confirm destructive action in interactive mode only.
        try:
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            platform = str(getattr(app, "platformName", lambda: "")()).lower() if app is not None else ""
        except Exception:
            platform = ""
        if self.isVisible() and platform not in {"offscreen", "minimal", "vnc"}:
            answer = QMessageBox.question(
                self,
                t("editor.remove"),
                t("editor.confirm_remove_variant"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        self._save_current_variant()
        self._variant_data.pop(row)
        self._refresh_variant_list(select_row=min(row, len(self._variant_data) - 1))
        if hasattr(self, "variant_status"):
            self.variant_status.setText(t("editor.variant_removed"))

    def _move_variant_up(self) -> None:
        row = self._current_variant_row
        if row <= 0 or row >= len(self._variant_data):
            return
        self._save_current_variant()
        self._variant_data[row - 1], self._variant_data[row] = self._variant_data[row], self._variant_data[row - 1]
        self._refresh_variant_list(select_row=row - 1)
        if hasattr(self, "variant_status"):
            self.variant_status.setText(t("editor.variant_moved"))

    def _move_variant_down(self) -> None:
        row = self._current_variant_row
        if row < 0 or row >= len(self._variant_data) - 1:
            return
        self._save_current_variant()
        self._variant_data[row + 1], self._variant_data[row] = self._variant_data[row], self._variant_data[row + 1]
        self._refresh_variant_list(select_row=row + 1)
        if hasattr(self, "variant_status"):
            self.variant_status.setText(t("editor.variant_moved"))

    def _save(self) -> None:
        # The live editor widgets are authoritative: never save the stale cache.
        self._save_current_variant()
        title = self.title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, t("editor.error.validation"), t("editor.error.title_required"))
            return

        pid = self.id_edit.text().strip()
        if not pid:
            seed = _strip_accents(title).lower()
            pid = re.sub(r"[^a-z0-9_]+", "_", seed).strip("_") or f"prompt_{hashlib.sha256(title.encode('utf-8')).hexdigest()[:8]}"
        pid = re.sub(r"_+", "_", pid)
        if not pid:
            pid = f"prompt_{hashlib.sha256(title.encode('utf-8')).hexdigest()[:8]}"

        # Validate before touching disk: a Windows reserved id/category or an
        # unsafe id must produce a clear message, not a later "Save Error".
        try:
            pid = _validate_slug(pid, field="id")
        except PromptValidationError as exc:
            QMessageBox.warning(self, t("editor.error.invalid_id"), str(exc))
            return

        # Renaming an existing prompt onto another prompt's id is refused
        # before any write. Overwriting another prompt must never happen as a
        # side effect of a rename; the user is told to pick another id.
        if self.prompt and pid != self.prompt.id:
            target = self.library.get_prompt(pid)
            if target is not None:
                QMessageBox.warning(
                    self, t("editor.error.duplicate_id"),
                    t("editor.error.duplicate_id_body").format(id=pid, title=target.title),
                )
                return

        # Check for duplicate ID on new prompts; explicit confirmation required,
        # and still no silent overwrite: backup + safe replace path.
        overwrite_existing = False
        if not self.prompt and self.library.get_prompt(pid):
            ret = QMessageBox.question(
                self, t("editor.error.duplicate_id"),
                t("editor.confirm.overwrite").format(id=pid),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ret != QMessageBox.StandardButton.Yes:
                return
            overwrite_existing = True

        cat = self.cat_combo.currentData()
        if cat == "__new__":
            cat = self.new_cat_edit.text().strip().lower().replace(" ", "_")
            if not cat:
                QMessageBox.warning(self, t("editor.error.validation"), t("editor.error.enter_category"))
                return
        if cat:
            try:
                cat = _slugify(cat, field="category", fold_spaces=True)
            except PromptValidationError as exc:
                QMessageBox.warning(self, t("editor.field.category"), str(exc))
                return

        if not self._variant_data:
            QMessageBox.warning(self, t("editor.error.validation"), t("editor.error.one_variant"))
            return

        names = [(vd.get("name", "") or "").strip().lower() for vd in self._variant_data]
        names = [n for n in names if n]
        if len(names) != len(set(names)):
            QMessageBox.warning(self, t("editor.error.validation"), t("editor.error.duplicate_variant_name"))
            return

        variants = {}
        for vd in self._variant_data:
            llm = vd["llm"]
            prompt_text = vd.get("prompt", "").strip()
            if not prompt_text and not self.prompt:
                continue
            variants[llm] = LLMVariant(
                llm=llm,
                prompt=prompt_text or "TODO: add prompt text",
                notes=vd.get("notes", ""),
                system_prompt=vd.get("system_prompt", ""),
                name=(vd.get("name", "") or "").strip(),
            )
        if not variants:
            QMessageBox.warning(self, t("editor.error.validation"), t("editor.error.one_variant_text"))
            return

        has_named = any((vd.get("name", "") or "").strip() for vd in self._variant_data)
        if has_named:
            ret = QMessageBox.warning(
                self,
                t("editor.name_compat.title"),
                t("editor.name_compat.body"),
                QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Ok,
            )
            if ret != QMessageBox.StandardButton.Ok:
                return

        detected = {
            name
            for v in variants.values()
            for text in (v.prompt, v.system_prompt)
            for name in re.findall(r"\{\{([^{}]+)\}\}", text)
            if name.strip()
        }
        declared = set(self.prompt.variables) if self.prompt else set()
        variables = sorted(detected | declared)

        tags = [t.strip() for t in self.tags_edit.text().split(",") if t.strip()]

        new_prompt = Prompt(
            id=pid,
            title=title,
            category=cat,
            function=self.fn_combo.currentData() or "general",
            description=self.desc_edit.text().strip(),
            context=self.context_edit.toPlainText().strip(),
            source=self.source_edit.text().strip(),
            tags=tags,
            expected_result=self.expected_edit.toPlainText().strip(),
            variables=variables,
            variants=variants,
        )

        try:
            if self.prompt:
                self.library.replace_prompt(self.prompt, new_prompt)
            elif overwrite_existing:
                existing = self.library.get_prompt(pid)
                if existing is not None:
                    self.library.replace_prompt(existing, new_prompt)
                else:
                    self.library.save_prompt(new_prompt)
            else:
                self.library.save_prompt(new_prompt)
        except Exception as e:
            QMessageBox.warning(self, t("editor.error.save"), str(e))
            return
        self._dirty = False
        self._update_title()
        self.accept()
