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

from promptforge.core.library import _resolve_within, _validate_slug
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
        f"## Objective\n{desc_clean}.\n\nBe thorough and specific. Do not produce generic advice.",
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
    """Suggest a category based on description keywords."""
    desc_lower = description.lower()
    best_cat = "dev"
    best_score = 0
    for cat, keywords in CATEGORY_HINTS.items():
        score = sum(1 for kw in keywords if kw in desc_lower)
        if score > best_score:
            best_score = score
            best_cat = cat
    return best_cat


def _suggest_function(description: str) -> str:
    """Suggest a function based on description keywords."""
    desc_lower = description.lower()
    best_fn = "general"
    best_score = 0
    for fn, keywords in FUNCTION_HINTS.items():
        score = sum(1 for kw in keywords if kw in desc_lower)
        if score > best_score:
            best_score = score
            best_fn = fn
    return best_fn


def _suggest_title(description: str) -> str:
    """Generate a title from the description."""
    desc = description.strip().rstrip(".")
    words = desc.split()
    # Take first 3-8 meaningful words
    stop_words = {"the", "a", "an", "to", "for", "of", "in", "on", "at", "with", "and", "or", "is", "are", "was", "were"}
    meaningful = [w for w in words if w.lower() not in stop_words and len(w) > 2]
    title_words = meaningful[:6]
    if not title_words:
        return "Custom Prompt"
    return " ".join(w.capitalize() if i == 0 else w for i, w in enumerate(title_words))


def _suggest_id(title: str) -> str:
    """Generate a snake_case ID from title."""
    sid = re.sub(r"[^a-zA-Z0-9\s]", "", title.lower())
    sid = re.sub(r"\s+", "_", sid.strip())[:60]
    return sid or "custom_prompt"


def _detect_variables(text: str) -> list[str]:
    """Detect {{PLACEHOLDER}} variables, including Unicode and punctuation."""
    names = {name.strip() for name in re.findall(r"\{\{([^{}]+)\}\}", text)}
    return sorted(name for name in names if name)


# ── Public API ─────────────────────────────────────────────────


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

    def to_prompt_json(self) -> dict:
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
        category = _validate_slug(self.category, field="category")
        pid = _validate_slug(self.id, field="id")
        prompts_dir = _resolve_within(library_dir, "prompts")
        cat_dir = _resolve_within(prompts_dir, category)
        cat_dir.mkdir(parents=True, exist_ok=True)
        # Avoid silently destroying an existing prompt when generated IDs collide.
        candidate_id = pid
        counter = 2
        while (cat_dir / f"{candidate_id}.json").exists():
            suffix = f"_{counter}"
            candidate_id = f"{pid[:128 - len(suffix)]}{suffix}"
            counter += 1

        out = _resolve_within(cat_dir, f"{candidate_id}.json")
        tmp = out.with_name(f".{out.name}.tmp")
        payload = self.to_prompt_json()
        payload["id"] = candidate_id
        try:
            tmp.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            tmp.replace(out)
        finally:
            if tmp.is_file():
                tmp.unlink(missing_ok=True)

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
    cat = _validate_slug(raw_cat.lower().replace(" ", "_").replace("-", "_"), field="category")
    fn = function or _suggest_function(description)
    prompt_text = _build_prompt(description, level, cat, fn, llm)
    title = _suggest_title(description)
    pid = _validate_slug(_suggest_id(title), field="id")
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


def suggest(description: str) -> dict:
    """Suggest category, function, and level for a description without generating."""
    return {
        "category": _suggest_category(description),
        "function": _suggest_function(description),
        "suggested_title": _suggest_title(description),
        "levels": list(LEVELS.keys()),
    }
