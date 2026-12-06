#!/usr/bin/env python3
"""PromptForge v0.2.1 — local prompt generator.

Takes a user description in natural language and generates a structured,
production-ready prompt with optional level-based templates.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from promptforge.core.library import (
    _resolve_within,
    _slugify,
    _strip_accents,
)
from promptforge.core.models import LLM_CHOICES

logger = logging.getLogger(__name__)

# ── Level definitions ──────────────────────────────────────────

LEVELS = {
    "junior": {
        "label": "Junior",
        "description": "Hand-holding style, explicit step-by-step, basic structure",
    },
    "mid": {
        "label": "Mid",
        "description": "Balanced detail, standard sections, moderate autonomy",
    },
    "senior": {
        "label": "Senior",
        "description": "Assumes competence, focuses on edge cases & trade-offs",
    },
    "staff": {
        "label": "Staff Engineer",
        "description": "Strategic context, architectural thinking, anti-patterns, measurement",
    },
}

# ── Category hints (keywords → suggested category) ─────────────

CATEGORY_HINTS: dict[str, list[str]] = {
    "architecture": ["architecture", "c4", "system design", "component", "layer", "coupling", "structure", "diagram", "pattern"],
    "dev": ["code", "implement", "develop", "programming", "function", "class", "module", "api", "feature", "logic"],
    "review": ["review", "audit", "inspect", "check", "quality", "cr", "pull request"],
    "security": ["security", "vulnerability", "cve", "threat", "auth", "permission", "encrypt", "owasp", "harden"],
    "business": ["business", "market", "freelance", "pricing", "strategy", "monetize", "client", "sales"],
    "workflow": ["workflow", "process", "pipeline", "step", "automate", "procedure", "checklist"],
    "database": ["database", "sql", "query", "schema", "table", "index", "migration", "nosql"],
    "testing": ["test", "unit test", "integration test", "coverage", "qa", "assertion"],
    "devops": ["devops", "ci/cd", "deploy", "docker", "kubernetes", "infrastructure", "terraform"],
    "performance": ["performance", "slow", "latency", "throughput", "bottleneck", "profile", "optimize"],
    "observability": ["observability", "monitor", "logging", "tracing", "metrics", "alert", "grafana"],
    "quality": ["quality", "lint", "static analysis", "complexity", "coverage", "standards"],
    "meta": ["prompt", "meta", "template", "generator"],
    "session": ["session", "resume", "onboarding", "brainstorm", "continuation"],
    "gsm": ["gsm", "phone", "repair", "dongle", "firmware", "mobile"],
}

# ── Assisted builder choices (optional, selectable) ─────────────

TASK_CHOICES = [
    ("analyze", "Analyser / Analyze"),
    ("create", "Créer / Create"),
    ("fix", "Corriger / Fix"),
    ("explain", "Expliquer / Explain"),
    ("optimize", "Optimiser / Optimize"),
    ("compare", "Comparer / Compare"),
    ("summarize", "Résumer / Summarize"),
    ("automate", "Automatiser / Automate"),
    ("verify", "Vérifier / Verify"),
    ("design", "Concevoir / Design"),
]

FORMAT_CHOICES = [
    ("structured_text", "Texte structuré / Structured text"),
    ("report", "Rapport / Report"),
    ("code", "Code"),
    ("table", "Tableau / Table"),
    ("steps", "Liste d'étapes / Step list"),
    ("checklist", "Checklist"),
    ("documentation", "Documentation"),
    ("action_plan", "Plan d'action / Action plan"),
]

DETAIL_CHOICES = [
    ("concise", "Concis / Concise"),
    ("standard", "Standard"),
    ("detailed", "Détaillé / Detailed"),
    ("expert", "Expert"),
]

CONSTRAINT_CHOICES = [
    ("no_file_changes", "Ne pas modifier les fichiers / Do not modify files"),
    ("preserve_existing", "Préserver l'existant / Preserve existing"),
    ("verify_before_action", "Vérifier avant toute action / Verify before action"),
    ("explain_changes", "Expliquer les changements / Explain changes"),
    ("provide_tests", "Fournir des tests / Provide tests"),
    ("state_uncertainties", "Signaler les incertitudes / State uncertainties"),
    ("no_invention", "Ne rien inventer / Do not invent"),
    ("confirm_sensitive", "Demander confirmation avant opération sensible / Confirm before sensitive action"),
]

AUDIENCE_CHOICES = [
    ("beginner", "Débutant / Beginner"),
    ("intermediate", "Intermédiaire / Intermediate"),
    ("developer", "Développeur / Developer"),
    ("expert", "Expert"),
    ("tech_team", "Équipe technique / Tech team"),
    ("business_user", "Utilisateur métier / Business user"),
]


def compose_description(
    free_text: str = "",
    *,
    tasks: list[str] | None = None,
    output_format: str = "",
    detail: str = "",
    constraints: list[str] | None = None,
    audience: str = "",
) -> str:
    """Compose a coherent instruction from free text + optional assisted choices.

    - Never overwrites free text.
    - Returns free text unchanged when no choices are selected.
    - Avoids duplicates and keeps output deterministic.
    """
    text = (free_text or "").strip()
    tasks = [t for t in (tasks or []) if t]
    constraints = [c for c in (constraints or []) if c]
    output_format = (output_format or "").strip()
    detail = (detail or "").strip()
    audience = (audience or "").strip()

    has_choices = bool(tasks or output_format or detail or constraints or audience)
    if not has_choices:
        return text

    label = {k: v for k, v in TASK_CHOICES}
    fmt_label = {k: v for k, v in FORMAT_CHOICES}
    det_label = {k: v for k, v in DETAIL_CHOICES}
    con_label = {k: v for k, v in CONSTRAINT_CHOICES}
    aud_label = {k: v for k, v in AUDIENCE_CHOICES}

    parts: list[str] = []
    if text:
        parts.append(text.rstrip('.') + '.')

    if tasks:
        names = [label.get(t, t) for t in dict.fromkeys(tasks)]
        parts.append('Task type: ' + ', '.join(names) + '.')
    if output_format and output_format in fmt_label:
        parts.append('Expected output format: ' + fmt_label[output_format] + '.')
    if detail and detail in det_label:
        parts.append('Detail level: ' + det_label[detail] + '.')
    if audience and audience in aud_label:
        parts.append('Target audience: ' + aud_label[audience] + '.')
    if constraints:
        names = [con_label.get(c, c) for c in dict.fromkeys(constraints)]
        parts.append('Constraints: ' + '; '.join(names) + '.')

    seen: set[str] = set()
    out: list[str] = []
    for part in parts:
        key = part.strip().lower()
        if key and key not in seen:
            seen.add(key)
            out.append(part.strip())
    return '\n'.join(out).strip()


# ── Function hints ──────────────────────────────────────────────

FUNCTION_HINTS: dict[str, list[str]] = {
    "audit": ["audit", "inspect", "assess", "evaluate"],
    "review": ["review", "verify", "check", "cr"],
    "refactor": ["refactor", "restructure", "clean", "improve code"],
    "generate": ["generate", "create", "produce", "write", "build"],
    "debug": ["debug", "fix", "bug", "error", "crash", "issue"],
    "plan": ["plan", "design", "architect", "strategy", "roadmap"],
    "design": ["design", "ui", "ux", "interface", "schema", "model"],
    "secure": ["secure", "harden", "protect", "vulnerability"],
    "analyze": ["analyze", "understand", "explain", "diagram"],
    "research": ["research", "market research", "evidence dossier", "investigate sources"],
    "configure": ["configure", "configuration", "setup", "settings"],
    "optimize": ["optimize", "speed up", "improve perf", "reduce cost"],
    "test": ["test", "coverage", "assert"],
    "deploy": ["deploy", "release", "ci/cd", "ship"],
    "document": ["document", "readme", "changelog", "docs"],
    "migrate": ["migrate", "port", "upgrade", "transition"],
    "monitor": ["monitor", "observe", "alert", "dashboard"],
}

# ── Level prompt templates ─────────────────────────────────────


def _build_prompt(
    description: str,
    level: str,
    category: str,
    function: str,
    llm: str,
) -> str:
    """Build a structured prompt from user description and level."""
    desc_clean = description.strip().rstrip(".")

    # Level context
    level_intros = {
        "junior": (
            "You are a helpful junior developer. Follow these instructions carefully, "
            "one step at a time. Do not skip steps. Explain any assumptions you make."
        ),
        "mid": (
            "You are a competent developer with solid experience. "
            "Complete the following task with attention to edge cases and error handling."
        ),
        "senior": (
            "You are a senior engineer. Think about trade-offs, edge cases, "
            "and real-world implications. Avoid over-engineering. Be opinionated where it matters."
        ),
        "staff": (
            "You are a staff engineer operating at the highest level of technical leadership. "
            "Consider system-level impact, long-term maintainability, organizational context, "
            "and measurable outcomes. Anticipate failure modes. Recommend what to do AND what NOT to do."
        ),
    }

    intro = level_intros.get(level, level_intros["mid"])

    # Build structured sections
    sections = [
        f"## Objective\n{desc_clean}.\n\nBe thorough and specific. Do not produce generic advice.\n\nRespond in the same language as the task description.",
        f"## Task classification\n- Category: {category}\n- Function: {function}",
        "## Context\n"
        "- Project: describe the relevant codebase, system, or domain\n"
        "- Constraints: list any technical, time, or resource limitations\n"
        "- Dependencies: note any external systems or teams involved",
    ]

    if level in ("senior", "staff"):
        sections.append(
            "## Trade-offs & Anti-patterns\n"
            "- What NOT to do (common mistakes in this area)\n"
            "- Known anti-patterns to avoid\n"
            "- When to break the rules (pragmatism over purity)"
        )

    if level == "staff":
        sections.append(
            "## Measurable Outcomes\n"
            "- Define success criteria (quantitative where possible)\n"
            "- What metrics will show this worked?\n"
            "- What regression signals to watch for"
        )

    sections.append(
        "## Output Format\n"
        "Provide your response in a clear, structured format with:\n"
        "- Summary (2-3 sentences)\n"
        "- Main analysis or implementation\n"
        "- Risks and mitigations\n"
        "- Next steps or recommendations"
    )

    if level in ("senior", "staff"):
        sections.append(
            "## Quality Checklist\n"
            "- [ ] Edge cases handled\n"
            "- [ ] Error states considered\n"
            "- [ ] Performance implications reviewed\n"
            "- [ ] Security implications reviewed\n"
            "- [ ] Backward compatibility maintained"
        )

    prompt_parts = [f"{intro}\n"]
    prompt_parts.extend(sections)

    return "\n\n".join(prompt_parts)


def _suggest_category(description: str) -> str:
    """Suggest a category based on description keywords (accent/case-insensitive)."""
    desc_l = _strip_accents(description).lower()
    best_cat = "dev"
    best_score = 0
    for cat, keywords in CATEGORY_HINTS.items():
        score = sum(1 for kw in keywords if _strip_accents(kw).lower() in desc_l)
        if score > best_score:
            best_score = score
            best_cat = cat
    return best_cat


def _suggest_function(description: str) -> str:
    """Suggest a function based on description keywords (accent/case-insensitive)."""
    desc_l = _strip_accents(description).lower()
    best_fn = "general"
    best_score = 0
    for fn, keywords in FUNCTION_HINTS.items():
        score = sum(1 for kw in keywords if _strip_accents(kw).lower() in desc_l)
        if score > best_score:
            best_score = score
            best_fn = fn
    return best_fn


_STOP_WORDS = {
    "the", "a", "an", "to", "for", "of", "in", "on", "at", "with", "and", "or", "is", "are",
    "was", "were", "le", "la", "les", "un", "une", "des", "du", "de", "et", "ou", "pour",
    "avec", "dans", "par", "sur", "au", "aux", "ce", "cette", "ces", "qui", "que", "dont",
}


def _suggest_title(description: str) -> str:
    """Generate a title from the description, accent-folded and stop-word trimmed."""
    desc = _strip_accents(description).lower()
    words = desc.replace(",", " ").replace(";", " ").split()
    meaningful = [w for w in words if w not in _STOP_WORDS and len(w) > 1]
    title_words = [w for w in meaningful if len(w) > 2][:8]
    while title_words and title_words[-1] in _STOP_WORDS:
        title_words.pop()
    if not title_words:
        return "Custom Prompt"
    return " ".join(w[0].upper() + w[1:] for w in title_words)


def _suggest_id(title: str) -> str:
    """Generate an ASCII snake_case ID from a title, keeping accents folded safely."""
    from promptforge.core.integrity import is_windows_reserved_name

    sid = re.sub(r"[^a-z0-9\s]", "", _strip_accents(title).lower())
    sid = re.sub(r"\s+", "_", sid.strip())[:60]
    sid = sid or "custom_prompt"
    if is_windows_reserved_name(sid):
        sid = f"{sid}_prompt"
    return sid


def _detect_variables(text: str) -> list[str]:
    """Detect {{PLACEHOLDER}} variables, including Unicode and punctuation."""
    names = {name.strip() for name in re.findall(r"\{\{([^{}]+)\}\}", text)}
    return sorted(name for name in names if name)


# ── Public API ─────────────────────────────────────────────────


@dataclass
class GeneratorOptions:
    tasks: list[str] = field(default_factory=list)
    output_format: str = ""
    detail: str = ""
    constraints: list[str] = field(default_factory=list)
    audience: str = ""


@dataclass
class GeneratedPrompt:
    id: str
    title: str
    description: str
    category: str
    function: str
    level: str
    llm: str
    prompt: str
    variables: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)

    def to_prompt_json(self) -> dict[str, Any]:
        """Convert to the standard prompt JSON format."""
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "function": self.function,
            "description": self.description,
            "context": self.description,
            "source": f"Generated by PromptForge Generator ({self.level})",
            "tags": self.tags,
            "expected_result": "See generated prompt for expected output.",
            "variables": self.variables,
            "variants": {
                self.llm: {
                    "llm": self.llm,
                    "prompt": self.prompt,
                    "notes": f"{self.llm.capitalize()} — {self.level} level",
                    "system_prompt": "",
                }
            },
        }

    def save_to_library(self, library_dir: Path) -> Path:
        """Save this prompt to the library directory. Returns the file path."""
        library_dir = Path(library_dir)
        category = _slugify(self.category, field="category", fold_spaces=True)
        pid = _slugify(self.id, field="id")
        prompts_dir = _resolve_within(library_dir, "prompts")
        cat_dir = _resolve_within(prompts_dir, category)
        cat_dir.mkdir(parents=True, exist_ok=True)
        # Avoid silently creating an ambiguous cross-category duplicate id.
        # The core `save_prompt` guard refuses a same-id prompt in another
        # category; `save_to_library` writes directly, so it must scan every
        # category here. Existing ids anywhere in the writable library force a
        # numeric suffix instead of a duplicate. `_load_prompts_dir` detects
        # duplicates by JSON `id`, so collect BOTH the filename stem AND the
        # JSON `id` (a hand-named file can have id != stem).
        existing_ids: set[str] = set()
        if prompts_dir.is_dir():
            for existing in prompts_dir.rglob("*.json"):
                if not existing.is_file():
                    continue
                existing_ids.add(existing.stem)
                try:
                    data = json.loads(existing.read_text(encoding="utf-8"))
                except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                    continue
                if isinstance(data, dict) and isinstance(data.get("id"), str):
                    existing_ids.add(data["id"])
        candidate_id = pid
        counter = 2
        while candidate_id in existing_ids or (cat_dir / f"{candidate_id}.json").exists():
            suffix = f"_{counter}"
            candidate_id = f"{pid[:128 - len(suffix)]}{suffix}"
            counter += 1

        out = _resolve_within(cat_dir, f"{candidate_id}.json")
        payload = self.to_prompt_json()
        payload["id"] = candidate_id
        # Atomic, no overwrite: if a concurrent writer created the same file
        # between the counter check and the write, fail loudly instead of
        # destroying it. Unique temp name, no predictable `.tmp`.
        from promptforge.core.integrity import atomic_write_json
        atomic_write_json(out, payload, overwrite=False)

        self.id = candidate_id
        logger.info("Saved generated prompt: %s", out)
        return out


def generate(
    description: str,
    level: str = "staff",
    category: str | None = None,
    function: str | None = None,
    llm: str = "claude",
) -> GeneratedPrompt:
    """Generate a structured prompt from a user description.

    Args:
        description: Natural language description of what the prompt should do.
        level: Template level (junior, mid, senior, staff).
        category: Explicit category, or None for auto-suggest.
        function: Explicit function, or None for auto-suggest.
        llm: Target LLM.

    Returns:
        A GeneratedPrompt instance.
    """
    if not isinstance(description, str) or not description.strip():
        raise ValueError("description must be a non-empty string")
    description = description.strip()
    if level not in LEVELS:
        level = "mid"
    if llm not in LLM_CHOICES:
        llm = "claude"

    raw_cat = category or _suggest_category(description)
    cat = _slugify(raw_cat, field="category", fold_spaces=True)
    fn = function or _suggest_function(description)
    prompt_text = _build_prompt(description, level, cat, fn, llm)
    title = _suggest_title(description)
    pid = _slugify(_suggest_id(title), field="id")
    # Union des variables détectées dans description ET prompt_text (pas de court-circuit)
    detected_desc = set(_detect_variables(description))
    detected_prompt = set(_detect_variables(prompt_text))
    variables = sorted(detected_desc | detected_prompt)

    tags = [cat, fn, level]
    if level == "staff":
        tags.append("staff-engineer")

    return GeneratedPrompt(
        id=pid,
        title=title,
        description=description,
        category=cat,
        function=fn,
        level=level,
        llm=llm,
        prompt=prompt_text,
        variables=variables,
        tags=tags,
    )


def suggest(description: str) -> dict[str, Any]:
    """Suggest category, function, and level for a description without generating."""
    return {
        "category": _suggest_category(description),
        "function": _suggest_function(description),
        "suggested_title": _suggest_title(description),
        "levels": list(LEVELS.keys()),
    }
