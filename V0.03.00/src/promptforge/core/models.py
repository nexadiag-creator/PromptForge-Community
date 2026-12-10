from __future__ import annotations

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
    name: str = ""


@dataclass
class Category:
    id: str
    name: str
    description: str = ""
    icon: str = ""
    count: int = 0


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
        from promptforge.core.templating import extract_variables

        vars_set: set[str] = set()
        if llm_key and llm_key in self.variants:
            v = self.variants[llm_key]
            vars_set.update(extract_variables(v.prompt))
            vars_set.update(extract_variables(v.system_prompt))
        else:
            for v in self.variants.values():
                vars_set.update(extract_variables(v.prompt))
                vars_set.update(extract_variables(v.system_prompt))
        return sorted(vars_set)
