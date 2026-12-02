from __future__ import annotations

import re
from dataclasses import dataclass, field

LLM_CHOICES = [
    "claude", "gpt", "gemini", "mistral", "groq",
    "deepseek", "openrouter", "cerebras", "copilot",
]
FUNCTION_CHOICES = [
    "audit", "review", "refactor", "generate", "debug",
    "plan", "design", "secure", "analyze", "optimize",
    "test", "deploy", "document", "migrate", "monitor",
    "research", "configure",
]

_LLM_FALLBACK_ORDER = tuple(LLM_CHOICES)


@dataclass
class LLMVariant:
    llm: str
    prompt: str
    notes: str = ""
    system_prompt: str = ""


@dataclass
class Category:
    id: str
    name: str
    description: str = ""
    icon: str = ""
    count: int = 0


@dataclass
class Function:
    id: str
    name: str
    description: str = ""
    icon: str = ""


_RESERVED_ATTRS = frozenset({
    "id", "title", "category", "function", "description", "context",
    "source", "tags", "variants", "expected_result", "variables",
    "best_variant", "detect_variables",
})


@dataclass
class Prompt:
    id: str
    title: str
    category: str
    function: str
    description: str = ""
    context: str = ""
    source: str = ""
    tags: list[str] = field(default_factory=list)
    variants: dict[str, LLMVariant] = field(default_factory=dict)
    expected_result: str = ""
    variables: list[str] = field(default_factory=list)

    def best_variant(self, preferred_llm: str | None = None) -> LLMVariant | None:
        if preferred_llm and preferred_llm in self.variants:
            return self.variants[preferred_llm]
        for llm in _LLM_FALLBACK_ORDER:
            if llm in self.variants:
                return self.variants[llm]
        for v in self.variants.values():
            return v
        return None

    def detect_variables(self, llm_key: str | None = None) -> list[str]:
        vars_set: set[str] = set()
        pattern = r"\{\{([^{}]+)\}\}"
        if llm_key and llm_key in self.variants:
            vars_set |= {name.strip() for name in re.findall(pattern, self.variants[llm_key].prompt)}
            # Inclure également les variables du system_prompt de cette variante
            if self.variants[llm_key].system_prompt:
                vars_set |= {name.strip() for name in re.findall(pattern, self.variants[llm_key].system_prompt)}
        else:
            for v in self.variants.values():
                vars_set |= {name.strip() for name in re.findall(pattern, v.prompt)}
                # Inclure également les variables du system_prompt de chaque variante
                if v.system_prompt:
                    vars_set |= {name.strip() for name in re.findall(pattern, v.system_prompt)}
        return sorted(name for name in vars_set if name)
