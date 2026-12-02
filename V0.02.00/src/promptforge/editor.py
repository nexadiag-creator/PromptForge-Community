"""PromptForge — Prompt Editor Dialog."""

from __future__ import annotations

import hashlib
import re

from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from promptforge.core.library import PromptLibrary
from promptforge.core.models import FUNCTION_CHOICES, LLM_CHOICES, LLMVariant, Prompt
from promptforge.theme import ACCENT, BORDER, DARK_BG, MONO, SURFACE, TEXT, TEXT_DIM, TEXT_MUTED


class PromptEditor(QDialog):
    def __init__(self, library: PromptLibrary, prompt: Prompt | None = None, parent=None):
        super().__init__(parent)
        self.library = library
        self.prompt = prompt
        self.setWindowTitle("Edit Prompt" if prompt else "New Prompt")
        self.resize(900, 700)
        self.setStyleSheet(f"""
            QDialog {{ background:{DARK_BG}; color:{TEXT}; }}
            QGroupBox {{ font-size:10px; font-weight:700; color:{TEXT_DIM};
                border:1px solid {BORDER}; border-radius:6px; margin-top:12px;
                padding:14px 10px 6px; }}
            QGroupBox::title {{ subcontrol-origin:margin; padding:0 6px;
                background:{DARK_BG}; color:{ACCENT}; }}
            QLineEdit {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER};
                border-radius:4px; padding:6px 8px; font-size:12px; }}
            QLineEdit:focus {{ border-color:{ACCENT}; }}
            QTextEdit {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER};
                border-radius:4px; padding:6px; font-size:12px; font-family:{MONO}; }}
            QTextEdit:focus {{ border-color:{ACCENT}; }}
            QComboBox {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER};
                border-radius:4px; padding:4px 6px; font-size:12px; }}
            QComboBox:hover {{ border-color:{ACCENT}; }}
            QListWidget {{ background:{SURFACE}; border:1px solid {BORDER};
                border-radius:4px; font-size:12px; color:{TEXT}; }}
            QListWidget::item {{ padding:6px 10px; border-radius:3px; }}
            QListWidget::item:selected {{ background:{ACCENT}; color:{DARK_BG}; }}
            QPushButton {{ background:transparent; color:{TEXT}; border:1px solid {BORDER};
                border-radius:4px; padding:6px 14px; font-size:12px; font-weight:600; }}
            QPushButton:hover {{ background:{ACCENT}; color:{DARK_BG}; border-color:{ACCENT}; }}
            QPushButton:disabled {{ color:{TEXT_MUTED}; border-color:{BORDER}; }}
        """)

        self._build_ui()
        self._populate()
        QShortcut(QKeySequence("Ctrl+S"), self, self._save)

    def _build_ui(self):
        layout = QVBoxLayout(self)

        # ── Metadata form ──
        meta_group = QGroupBox("Metadata")
        meta_form = QFormLayout(meta_group)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Prompt title (e.g. Code Review — FinOps)")
        self.title_edit.returnPressed.connect(self._save)
        meta_form.addRow("Title:", self.title_edit)

        self.id_edit = QLineEdit()
        self.id_edit.setPlaceholderText("Auto-generated from title (e.g. code_review_finops)")
        meta_form.addRow("ID:", self.id_edit)
        self._id_manually_edited = False
        self.id_edit.textEdited.connect(lambda: setattr(self, '_id_manually_edited', True))
        self.title_edit.textChanged.connect(self._auto_id)

        self.cat_combo = QComboBox()
        for c in self.library.categories:
            self.cat_combo.addItem(c.name, c.id)
        self.cat_combo.addItem("New Category...", "__new__")
        self.cat_combo.currentIndexChanged.connect(self._on_cat_changed)
        meta_form.addRow("Category:", self.cat_combo)

        self.new_cat_edit = QLineEdit()
        self.new_cat_edit.setPlaceholderText("New category name")
        self.new_cat_edit.hide()
        meta_form.addRow(self.new_cat_edit)

        self.fn_combo = QComboBox()
        known_fns = ["general", *FUNCTION_CHOICES]
        known_fns.extend(
            fn for fn in self.library.functions
            if fn and fn != "general" and fn not in known_fns
        )
        for fn in dict.fromkeys(known_fns):
            self.fn_combo.addItem("General" if fn == "general" else fn.capitalize(), fn)
        meta_form.addRow("Function:", self.fn_combo)

        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("Short description")
        meta_form.addRow("Description:", self.desc_edit)

        self.context_edit = QTextEdit()
        self.context_edit.setMaximumHeight(60)
        self.context_edit.setPlaceholderText("Context / background for this prompt...")
        meta_form.addRow("Context:", self.context_edit)

        self.source_edit = QLineEdit()
        self.source_edit.setPlaceholderText("Original source file or reference")
        meta_form.addRow("Source:", self.source_edit)

        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("Comma-separated tags: code-review, finops, security")
        meta_form.addRow("Tags:", self.tags_edit)

        self.expected_edit = QTextEdit()
        self.expected_edit.setMaximumHeight(80)
        self.expected_edit.setPlaceholderText("Expected result description...")
        meta_form.addRow("Expected:", self.expected_edit)

        layout.addWidget(meta_group)

        # ── LLM Variants ──
        variants_group = QGroupBox("LLM Variants")
        variants_layout = QVBoxLayout(variants_group)

        variant_toolbar = QHBoxLayout()
        self.variant_list = QListWidget()
        self.variant_list.setFixedHeight(80)
        self.variant_list.currentRowChanged.connect(self._on_variant_selected)
        variant_toolbar.addWidget(self.variant_list, stretch=1)

        vbtn_col = QVBoxLayout()
        self.add_var_btn = QPushButton("+ Add")
        self.add_var_btn.clicked.connect(self._add_variant)
        self.del_var_btn = QPushButton("− Remove")
        self.del_var_btn.clicked.connect(self._remove_variant)
        self.del_var_btn.setEnabled(False)
        vbtn_col.addWidget(self.add_var_btn)
        vbtn_col.addWidget(self.del_var_btn)
        vbtn_col.addStretch()
        variant_toolbar.addLayout(vbtn_col)
        variants_layout.addLayout(variant_toolbar)

        self.llm_combo = QComboBox()
        for llm in LLM_CHOICES:
            self.llm_combo.addItem(llm.capitalize(), llm)
        self.llm_combo.currentIndexChanged.connect(self._on_variant_llm_changed)
        variants_layout.addWidget(QLabel("LLM:"))
        variants_layout.addWidget(self.llm_combo)

        self.var_prompt = QTextEdit()
        self.var_prompt.setPlaceholderText("Prompt text for this LLM...")
        variants_layout.addWidget(QLabel("Prompt:"))
        variants_layout.addWidget(self.var_prompt, stretch=1)

        self.var_notes = QLineEdit()
        self.var_notes.setPlaceholderText("Notes about this variant (optional)")
        variants_layout.addWidget(QLabel("Notes:"))
        variants_layout.addWidget(self.var_notes)

        self.var_system_prompt = QTextEdit()
        self.var_system_prompt.setMaximumHeight(60)
        self.var_system_prompt.setPlaceholderText("System prompt for this LLM (optional)")
        variants_layout.addWidget(QLabel("System Prompt:"))
        variants_layout.addWidget(self.var_system_prompt)

        layout.addWidget(variants_group, stretch=1)

        # ── Buttons ──
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._save)
        save_btn.setStyleSheet(f"background:{ACCENT}; color:{DARK_BG}; font-weight:700;")
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

        self._variant_data: list[dict] = []
        # Explicit index of the variant currently shown in the editor widgets.
        # We cannot rely on variant_list.currentRow() after a clear(), and the
        # rowChanged signal already exposes the *new* row when it fires.
        self._current_variant_row = -1

    def _populate(self):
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
            })
        self._refresh_variant_list()

    def _auto_id(self, text):
        if self._id_manually_edited:
            return
        pid = re.sub(r"[^a-z0-9_]", "_", text.lower().replace(" ", "_").replace("—", "")).strip("_")
        pid = re.sub(r"_+", "_", pid)
        if not pid:
            pid = f"prompt_{hashlib.sha256(text.encode('utf-8')).hexdigest()[:8]}"
        self.id_edit.setText(pid)

    def _on_cat_changed(self, idx):
        is_new = self.cat_combo.currentData() == "__new__"
        self.new_cat_edit.setVisible(is_new)

    def _refresh_variant_list(self, select_row: int | None = None):
        """Rebuild the list and re-select a variant without losing widget edits.

        ``select_row`` defaults to the variant currently shown. The selection is
        restored before signals are unblocked, then the widgets are repopulated
        explicitly so no stale text is left behind.
        """
        target = self._current_variant_row if select_row is None else select_row

        self.variant_list.blockSignals(True)
        self.variant_list.clear()
        for vd in self._variant_data:
            item = QListWidgetItem(vd["llm"].capitalize())
            self.variant_list.addItem(item)

        if not self._variant_data:
            self.variant_list.blockSignals(False)
            self._current_variant_row = -1
            self.llm_combo.setEnabled(False)
            self.var_prompt.setPlainText("")
            self.var_prompt.setEnabled(False)
            self.del_var_btn.setEnabled(False)
            return

        if target < 0 or target >= len(self._variant_data):
            target = 0
        self.variant_list.setCurrentRow(target)
        self.variant_list.blockSignals(False)
        self._current_variant_row = target
        self._load_variant(target)

    def _load_variant(self, row: int):
        """Show variant ``row`` in the editor widgets."""
        self.del_var_btn.setEnabled(row >= 0 and len(self._variant_data) > 1)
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
        self.var_prompt.setEnabled(True)

    def _on_variant_selected(self, row):
        # The rowChanged signal exposes the NEW row, so save the widgets against
        # the previously displayed row (tracked explicitly) before switching.
        if row == self._current_variant_row:
            return
        self._save_current_variant()
        self._current_variant_row = row
        self._load_variant(row)

    def _add_variant(self):
        # Save current variant data before switching
        self._save_current_variant()
        used = set(v["llm"] for v in self._variant_data)
        available = [llm for llm in LLM_CHOICES if llm not in used]
        if not available:
            QMessageBox.information(self, "All LLMs added", "All LLMs already have variants.")
            return
        llm = available[0]
        self._variant_data.append({"llm": llm, "prompt": "", "notes": "", "system_prompt": ""})
        self._refresh_variant_list(select_row=len(self._variant_data) - 1)

    def _on_variant_llm_changed(self, idx):
        """Validate LLM uniqueness when the variant LLM combo changes."""
        row = self._current_variant_row
        if row < 0 or row >= len(self._variant_data):
            return
        new_llm = self.llm_combo.currentData()
        if not new_llm:
            return
        for i, vd in enumerate(self._variant_data):
            if i != row and vd["llm"] == new_llm:
                QMessageBox.warning(self, "Duplicate LLM", f"LLM '{new_llm.capitalize()}' already exists.")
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

    def _save_current_variant(self):
        row = self._current_variant_row
        if row < 0 or row >= len(self._variant_data):
            return
        self._variant_data[row]["prompt"] = self.var_prompt.toPlainText()
        self._variant_data[row]["notes"] = self.var_notes.text()
        self._variant_data[row]["system_prompt"] = self.var_system_prompt.toPlainText()

    def _remove_variant(self):
        row = self._current_variant_row
        if row < 0 or len(self._variant_data) <= 1:
            return
        self._save_current_variant()
        self._variant_data.pop(row)
        self._refresh_variant_list(select_row=min(row, len(self._variant_data) - 1))

    def _save(self):
        # The live editor widgets are authoritative: never save the stale cache.
        self._save_current_variant()
        title = self.title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "Validation", "Title is required.")
            return

        pid = self.id_edit.text().strip() or re.sub(r"[^a-z0-9_]", "_", title.lower().replace(" ", "_").replace("—", "")).strip("_")
        if not pid:
            pid = f"prompt_{hashlib.sha256(title.encode('utf-8')).hexdigest()[:8]}"
        pid = re.sub(r"_+", "_", pid)

        # Check for duplicate ID on new prompts
        if not self.prompt and self.library.get_prompt(pid):
            ret = QMessageBox.question(
                self, "Duplicate ID",
                f"A prompt with ID '{pid}' already exists.\nOverwrite?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ret != QMessageBox.StandardButton.Yes:
                return

        cat = self.cat_combo.currentData()
        if cat == "__new__":
            cat = self.new_cat_edit.text().strip().lower().replace(" ", "_")
            if not cat:
                QMessageBox.warning(self, "Validation", "Enter a new category name.")
                return

        if not self._variant_data:
            QMessageBox.warning(self, "Validation", "At least one LLM variant is required.")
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
            )
        if not variants:
            QMessageBox.warning(self, "Validation", "At least one variant must contain prompt text.")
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
            else:
                self.library.save_prompt(new_prompt)
        except Exception as e:
            QMessageBox.warning(self, "Save Error", str(e))
            return
        self.accept()
