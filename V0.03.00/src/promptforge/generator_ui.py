"""Generator panel UI mixin (incremental extraction from _gui_app.py)."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from promptforge.core.models import LLM_CHOICES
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

logger = logging.getLogger(__name__)


if TYPE_CHECKING:
    class _GeneratorHost(QMainWindow):
        library: Any
        right_tabs: Any
        _generated: Any
        _pal: Any
        def _refresh_after_change(self) -> None: ...
        def _style_meta_label(self, lbl: Any) -> None: ...
        def _btn_secondary(self, btn: Any) -> None: ...
        def _btn_primary(self, btn: Any, color: str | None = None) -> None: ...
else:
    class _GeneratorHost:
        pass


class GeneratorUIMixin(_GeneratorHost):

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
        clear_btn.setToolTip("Décoche toutes les cases assistées (les listes déroulantes sont conservées)" if _lang == 'fr' else "Uncheck assisted checkboxes (dropdown selections are kept)")
        clear_btn.clicked.connect(self._clear_generator_selections)
        footer.addWidget(clear_btn)
        reset = QPushButton("Réinitialiser" if _lang == 'fr' else "Reset")
        reset.setToolTip("Réinitialise toutes les options assistées (le texte libre est conservé)" if _lang == 'fr' else "Reset all assisted options (free text is preserved)")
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

    def _clear_generator_selections(self) -> None:
        """Uncheck assisted checkboxes only; keep dropdown choices and free text."""
        for cb in getattr(self, 'gen_task_checks', []):
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)
        for cb in getattr(self, 'gen_constraint_checks', []):
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)
        self._update_gen_choices_summary()

    def _reset_generator_options(self) -> None:
        """Reset assisted checkboxes and dropdowns; keep free text fields."""
        self._clear_generator_selections()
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

