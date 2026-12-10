from __future__ import annotations

import re
import unicodedata

# Matches {{name}} and {{ name }}. Variable name is trimmed; must be non-empty
# and must not contain braces.
_VAR_RE = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")


def extract_variables(text: str | None) -> list[str]:
    """Return sorted unique variable names found in text.

    Supports both ``{{name}}`` and ``{{ name }}`` forms. Empty/whitespace-only
    names are ignored.
    """
    if not text:
        return []
    names = {m.group(1).strip() for m in _VAR_RE.finditer(text)}
    return sorted(n for n in names if n)


def render_template(text: str, values: dict[str, str] | None = None) -> str:
    """Replace ``{{var}}`` / ``{{ var }}`` tokens in a single pass.

    - Unknown variables are left unchanged.
    - Replacement values are inserted literally (never re-scanned for tokens).
    - Empty values are treated as "not provided" (token left unchanged) to
      preserve the existing unresolved-variable workflow.
    """
    if not text or not values:
        return text

    def _repl(match: re.Match[str]) -> str:
        key = match.group(1).strip()
        val = values.get(key)
        if val is None or val == "":
            return match.group(0)
        return str(val)

    return _VAR_RE.sub(_repl, text)


def unresolved_variables(text: str | None) -> list[str]:
    """Return sorted unique variable names still present in text."""
    return extract_variables(text)


def fold_search(text: str) -> str:
    """Normalize text for case/accent-insensitive search."""
    if not text:
        return ""
    nfkd = unicodedata.normalize("NFKD", text)
    stripped = "".join(c for c in nfkd if not unicodedata.combining(c))
    return stripped.casefold()
