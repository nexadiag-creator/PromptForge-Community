"""Single source of truth for Windows reserved device names (POSIX + Windows safe)."""
from __future__ import annotations

# Windows reserved device names incl. case/extension variants.
WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *{f"COM{i}" for i in range(1, 10)},
    *{f"LPT{i}" for i in range(1, 10)},
}


def is_windows_reserved_name(value: str) -> bool:
    """True if `value` maps to a Windows reserved name (incl. extensions/casing)."""
    stem = value.strip().rstrip(".").split(".", 1)[0].upper()
    return stem in WINDOWS_RESERVED
