from __future__ import annotations

import json
import logging
import os
import re
import unicodedata
from pathlib import Path
from typing import Any

from promptforge.core.models import (
    FUNCTION_CHOICES,
    Category,
    LLMVariant,
    Prompt,
)
from promptforge.core.paths import ensure_dir, user_data_dir
from promptforge.core.winnames import is_windows_reserved_name

logger = logging.getLogger(__name__)

_SLUG_RE = re.compile(r"^[a-z0-9_-]+$")
_MAX_SLUG_LEN = 128
# Same ceiling on save and load (DoS guard). Saves now refuse oversized
# prompts with an explicit error instead of silently dropping them on reload.
MAX_PROMPT_JSON_BYTES = 2 * 1024 * 1024  # 2 Mo
# Markdown import is capped at the same 2 MiB ceiling as JSON (DoS guard).
MAX_PROMPT_MD_BYTES = 2 * 1024 * 1024  # 2 Mo


class PromptValidationError(ValueError):
    """Raised when prompt data, identifiers, or paths are unsafe/invalid."""


def _validate_slug(value: str, *, field: str) -> str:
    if not isinstance(value, str):
        raise PromptValidationError(f"{field} must be a string")
    slug = value.strip()
    if not slug:
        raise PromptValidationError(f"{field} must not be empty")
    if len(slug) > _MAX_SLUG_LEN:
        raise PromptValidationError(f"{field} is too long")
    if "/" in slug or "\\" in slug or ".." in slug:
        raise PromptValidationError(f"{field} contains forbidden path characters")
    if not _SLUG_RE.fullmatch(slug):
        raise PromptValidationError(
            f"{field} must match {_SLUG_RE.pattern}: {value!r}"
        )
    # Windows reserved names (CON, NUL, AUX, PRN, COM1-9, LPT1-9), any case,
    # including trailing dot / extension variants; single source of truth.
    if is_windows_reserved_name(slug):
        raise PromptValidationError(f"{field} is a Windows reserved name: {slug!r}")
    return slug


def _normalize_legacy_slug(value: str, *, field: str) -> tuple[str, bool]:
    """Accept legacy case-variant slugs by normalizing to lowercase.

    Read-tolerant only: returns (normalized_slug, was_normalized). The original
    file is never modified here. Collisions after normalization must be rejected
    by the caller. Non-case issues remain strict validation errors.
    """
    if not isinstance(value, str):
        raise PromptValidationError(f"{field} must be a string")
    raw = value.strip()
    lowered = raw.lower()
    if raw == lowered:
        return _validate_slug(raw, field=field), False
    # Only normalize when the lowercased form is a valid slug.
    normalized = _validate_slug(lowered, field=field)
    return normalized, True


def _windows_normalized(path: Path) -> str:
    """Normalize a path for containment checks on Windows.

    ``Path.resolve()`` may return an extended-length path (``\\\\?\\C:\\...``)
    for non-existent children, which is not comparable with the short form of
    its parent. Strip the prefix and use ``normcase`` so containment checks are
    stable while keeping symlink resolution.
    """
    text = str(path)
    if text.startswith("\\\\?\\"):
        text = text[4:]
    return os.path.normcase(text)


def _expect_str(v: Any, field: str, *, allow_empty: bool = True) -> str:
    if not isinstance(v, str):
        raise PromptValidationError(f"{field} must be a string")
    if not allow_empty and v == "":
        raise PromptValidationError(f"{field} must not be empty")
    return v


def _expect_str_list(v: Any, field: str) -> list[str]:
    if v is None:
        return []
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        raise PromptValidationError(f"{field} must be a list of strings")
    return list(v)


def _resolve_within(base: Path, *parts: str) -> Path:
    base_resolved = base.resolve()
    candidate = base_resolved.joinpath(*parts)
    resolved = candidate.resolve()
    try:
        resolved.relative_to(base_resolved)
        return resolved
    except ValueError:
        pass

    normalized_base = _windows_normalized(base_resolved)
    normalized_resolved = _windows_normalized(resolved)
    if normalized_resolved == normalized_base or normalized_resolved.startswith(
        normalized_base + os.sep
    ):
        return resolved
    raise PromptValidationError(f"Path escapes allowed directory: {candidate}")


def _find_library_dir() -> Path:
    """Locate the bundled assets/library/ directory relative to this package.

    No fallback to the current working directory: the bundled library location
    must be deterministic (package-relative) to avoid accidentally loading data
    from an arbitrary cwd.
    """
    p = Path(__file__).resolve().parent.parent / "assets" / "library"
    if p.is_dir():
        return p
    # The bundled library is optional in the local-first distribution (no private
    # prompts are shipped). Its absence is expected, not an error: the user
    # library is used alone. Log at debug level so a normal first run is silent.
    logger.debug(
        "Bundled library not found at %s (optional); using user library only", p
    )
    return p


def _strip_accents(text: str) -> str:
    """Decompose accented characters to their ASCII base for slug/ID use."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def _strip_combining_marks(text: str) -> str:
    """Remove combining marks while preserving non-Latin letters (search use)."""
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")


def _fold_search(text: str) -> str:
    """Case/diacritic-insensitive form for search matching; preserves Unicode scripts."""
    return _strip_combining_marks(text).casefold()


def _slugify(value: str, *, field: str, fold_spaces: bool = True) -> str:
    """ASCII, lowercase, accent-folded slug for ids and category folder names.

    ``Développement`` becomes ``developpement`` instead of being rejected;
    generated ids keep readable ASCII (``rediger_contrat``) rather than
    dropping accented letters. With ``fold_spaces=False`` the folded value
    must itself be a strict portable slug (no spaces/paths allowed), which
    keeps user-supplied identifiers strict. The result is validated, so
    reserved Windows names and unsafe characters are still refused.
    """
    base = _strip_accents(str(value)).lower()
    if "/" in base or "\\" in base or ".." in base:
        raise PromptValidationError(f"{field} contains forbidden path characters: {value!r}")
    folded = re.sub(r"[^a-z0-9_-]+", "_", base) if fold_spaces else base
    folded = folded.strip("_")
    if not folded:
        raise PromptValidationError(f"{field} must not be empty")
    return _validate_slug(folded, field=field)


def render_prompt_markdown(prompt: Prompt, variant: LLMVariant) -> str:
    """Shared round-trippable Markdown rendering for ONE (prompt, variant).

    Used by BOTH `PromptLibrary.export_prompts` (batch) and the GUI individual
    export, so single and batch exports are identical. Preserves every field
    that the Markdown parser can recover: title (NOT polluted with `(llm)`),
    optional blockquote description, `**Category:**`, `**Source :**`,
    `**Contexte :**`, `## Prompt`, `**System Prompt:**`, `**Notes:**`,
    `## Expected Result`. Markdown stays readable, not lossless; native JSON
    is the fidelity path.
    """
    content = f"# {prompt.title}\n"
    if prompt.description:
        content += f"\n> {prompt.description}\n"
    if prompt.category:
        content += f"\n**Category:** {prompt.category}\n"
    if prompt.source:
        content += f"\n**Source :** {prompt.source}\n"
    if prompt.context:
        content += f"\n**Contexte :** {prompt.context}\n"
    content += f"\n## Prompt\n{variant.prompt}\n"
    if variant.system_prompt:
        content += f"\n**System Prompt:**\n{variant.system_prompt}\n"
    if variant.notes:
        content += f"\n**Notes:**\n{variant.notes}\n"
    if prompt.expected_result:
        content += f"\n## Expected Result\n{prompt.expected_result}\n"
    return content


def _parse_markdown_prompt(path: Path, category: str) -> Prompt:
    """Parse a Markdown prompt file into a :class:`Prompt`.

    Markdown is a *readable* format, not a lossless native backup. This parser
    understands both the legacy hand-written layout (single ``## Prompt``
    section) and the layout produced by ``export_prompts`` (a ``## Prompt``
    section followed by ``**System Prompt:**`` / ``**Notes:**`` blocks and a
    ``## Expected Result`` section), so export → import keeps the title,
    description, notes and system prompt in their own fields. The identifier is
    normalized to the same safe slug rules as JSON. Invalid ids/categories
    raise :class:`PromptValidationError` instead of being accepted silently.
    """
    path = Path(path)
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise PromptValidationError(f"cannot read markdown file: {path}") from exc
    if size > MAX_PROMPT_MD_BYTES:
        raise PromptValidationError(
            f"File too large: {path.name} ({size} bytes > {MAX_PROMPT_MD_BYTES} bytes maximum)"
        )
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise PromptValidationError(f"invalid UTF-8 in {path}: {exc}") from exc
    title_m = re.search(r"^# (.+)", text, re.MULTILINE)
    title = title_m.group(1).strip() if title_m else path.stem.replace("_", " ").title()
    source_m = re.search(r"\*\*Source :\*\*\s*(.+)", text)
    source = source_m.group(1).strip() if source_m else ""
    context_m = re.search(r"\*\*Contexte :\*\*\s*(.+)", text)
    context = context_m.group(1).strip() if context_m else ""
    description_m = re.search(r"^> (.+)", text, re.MULTILINE)
    description = description_m.group(1).strip() if description_m else ""

    prompt_m = re.search(
        r"^## Prompt[^\n]*\n(.*?)(?=^\*\*System Prompt:\*\*|^\*\*Notes:\*\*|^\*\*Source :\*\*|^\*\*Contexte :\*\*|^## (?:Résultat attendu|Expected Result)|\Z)",
        text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    prompt_text = prompt_m.group(1).strip() if prompt_m else text
    system_m = re.search(
        r"^\*\*System Prompt:\*\*\s*\n?(.*?)(?=^\*\*Notes:\*\*|^\*\*Source :\*\*|^\*\*Contexte :\*\*|^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    system_prompt = system_m.group(1).strip() if system_m else ""
    notes_m = re.search(
        r"^\*\*Notes:\*\*\s*\n?(.*?)(?=^\*\*System Prompt:\*\*|^\*\*Source :\*\*|^\*\*Contexte :\*\*|^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    notes = notes_m.group(1).strip() if notes_m else ""
    result_m = re.search(
        r"^## (?:Résultat attendu|Expected Result)\s*\n(.+?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    expected = result_m.group(1).strip() if result_m else ""
    tags: list[str] = []
    function = "general"
    llm = "claude"

    stem_lower = _fold_search(path.stem)
    for known_llm in ("claude", "gpt", "gemini", "mistral", "groq", "deepseek", "openrouter", "cerebras", "copilot"):
        if known_llm in stem_lower:
            llm = known_llm
            break
    for known_fn in FUNCTION_CHOICES:
        if known_fn in stem_lower:
            function = known_fn
            tags.append(known_fn)
            break

    if "audit" in stem_lower:
        function = "audit"
    if "review" in stem_lower or "revue" in stem_lower or "reviser" in stem_lower:
        function = "review"
        if "review" not in tags:
            tags.append("review")
    if "security" in stem_lower or "securite" in stem_lower:
        function = "secure"
        tags.append("security")

    words = stem_lower.replace("_", " ").replace("-", " ").split()
    for w in words:
        if w in FUNCTION_CHOICES and w not in tags:
            tags.append(w)

    pid = _slugify(path.stem, field="id")
    # `**Category:**` written by the shared exporter (round-trip) takes
    # precedence over the caller-provided/default category.
    category_m = re.search(r"^\*\*Category:\*\*\s*(.+)", text, re.MULTILINE)
    effective_category = category_m.group(1).strip() if category_m else category
    cat = _slugify(effective_category, field="category")

    p = Prompt(
        id=pid,
        title=title,
        category=cat,
        function=function,
        description=description or (context[:120] if context else title),
        context=context,
        source=source,
        tags=list(set(tags)),
        expected_result=expected,
    )
    p.variants[llm] = LLMVariant(
        llm=llm, prompt=prompt_text, notes=notes or f"Migrated from {path.name}",
        system_prompt=system_prompt,
    )
    p.variables = p.detect_variables()
    return p


class PromptLibrary:
    def __init__(self, library_dir: Path | None = None, user_library_dir: Path | None = None):
        self.bundled_library_dir = _find_library_dir()
        if user_library_dir is not None:
            self.user_library_dir = Path(user_library_dir)
        elif library_dir is not None:
            # Backward compatibility: explicit library_dir is writable single-dir mode.
            self.user_library_dir = Path(library_dir)
        else:
            self.user_library_dir = user_data_dir() / "library"
        self._single_dir_mode = library_dir is not None and user_library_dir is None
        # library_dir is the writable/effective library dir for backward compatibility.
        self.library_dir = Path(library_dir) if library_dir is not None else self.user_library_dir
        self._prompts: list[Prompt] = []
        self._categories: dict[str, Category] = {}
        self._load()

    # ── loading ──────────────────────────────────────────────

    def _load(self) -> None:
        self._prompts.clear()
        self._categories.clear()
        self._load_errors: list[str] = []
        if self._single_dir_mode:
            self._load_from_dir(self.library_dir)
            return
        # Layered mode: bundled read-only assets + user writable library
        self._load_from_dir(self.bundled_library_dir)
        if self.user_library_dir != self.bundled_library_dir:
            self._load_from_dir(self.user_library_dir, override=True)

    def _load_from_dir(self, library_dir: Path, override: bool = False) -> None:
        if not library_dir.is_dir():
            if not override:
                # Normal in code-only distribution (no bundled prompts shipped).
                logger.debug("Library dir does not exist: %s", library_dir)
            return
        manifest = library_dir / "categories.json"
        if manifest.is_file():
            self._load_categories(manifest, override=override)
        else:
            self._load_categories_fs(library_dir, override=override)
        prompts_dir = library_dir / "prompts"
        if prompts_dir.is_dir():
            self._load_prompts_dir(prompts_dir, override=override)

    def _load_categories(self, path: Path, override: bool = False) -> None:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            for entry in data:
                c = Category(**entry)
                if override or c.id not in self._categories:
                    self._categories[c.id] = c
        except Exception as exc:
            logger.warning("Failed to load categories.json: %s", exc)
            self._load_categories_fs(path.parent, override=override)

    def _load_categories_fs(self, library_dir: Path | None = None, override: bool = False) -> None:
        base = library_dir or self.library_dir
        prompts_dir = base / "prompts"
        if prompts_dir.is_dir():
            for d in sorted(prompts_dir.iterdir()):
                if d.is_symlink():
                    logger.warning("Symlink skipped for category directory: %s", d)
                    continue
                if d.is_dir() and (override or d.name not in self._categories):
                    self._categories[d.name] = Category(
                        id=d.name, name=d.name.replace("_", " ").title()
                    )

    def _load_prompts_dir(self, prompts_dir: Path, override: bool = False) -> None:
        # Duplicate ids *within the same directory* are ambiguous and must be
        # reported, not silently resolved by load order. `override` only means
        # "this layer may replace the previous layer" (bundled -> user).
        seen_here: set[str] = set()
        for cat_dir in sorted(prompts_dir.iterdir()):
            # Vérifier les liens symboliques au niveau des catégories
            if cat_dir.is_symlink():
                logger.warning("Symlink skipped for category directory: %s", cat_dir)
                continue
            if not cat_dir.is_dir():
                continue
            cid = cat_dir.name
            if cid not in self._categories:
                self._categories[cid] = Category(id=cid, name=cid.replace("_", " ").title())
            for f in sorted(cat_dir.iterdir()):
                # Vérifier les liens symboliques au niveau des fichiers
                if f.is_symlink():
                    logger.warning("Symlink skipped for prompt file: %s", f)
                    continue
                if f.suffix == ".json":
                    p = self._load_prompt_json(f)
                elif f.suffix == ".md":
                    p = self._load_prompt_md(f, cid)
                else:
                    continue
                if not p:
                    continue
                if p.id in seen_here:
                    msg = (
                        f"{f.name}: duplicate prompt id '{p.id}' within {prompts_dir}; "
                        "ambiguous duplicate not silently replacing"
                    )
                    self._load_errors.append(msg)
                    logger.error(msg)
                    continue
                seen_here.add(p.id)
                existing_idx = next((i for i, ep in enumerate(self._prompts) if ep.id == p.id), None)
                if existing_idx is not None:
                    if override:
                        self._prompts[existing_idx] = p
                    else:
                        msg = f"Duplicate prompt id {p.id} ignored from {f}"
                        self._load_errors.append(msg)
                        logger.warning(msg)
                else:
                    self._prompts.append(p)

    def _load_prompt_json(self, path: Path) -> Prompt | None:
        # Limite de taille : 2 Mo maximum pour éviter le Dénie de Service.
        # The check lives inside the try block so an oversized file is recorded
        # as a load error instead of aborting the whole library load.
        max_size = MAX_PROMPT_JSON_BYTES  # unified with save-side 2 MiB limit
        try:
            size = path.stat().st_size
            if size > max_size:
                raise PromptValidationError(
                    f"File too large: {path.name} ({size} bytes > {max_size} bytes maximum)"
                )
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise PromptValidationError("prompt JSON must be an object")
            variants_raw = data.pop("variants", {})
            if not isinstance(variants_raw, dict) or not variants_raw:
                raise PromptValidationError("variants must be a non-empty object")
            variants: dict[str, LLMVariant] = {}
            for key, vdata in variants_raw.items():
                vkey, key_norm = _normalize_legacy_slug(key, field="variant key")
                if key_norm:
                    logger.warning(
                        "%s: normalized legacy variant key %r -> %r on load (source file unchanged)",
                        path.name, key, vkey,
                    )
                if vkey in variants:
                    raise PromptValidationError(
                        f"variant key collision after normalization: {key!r} -> {vkey!r}"
                    )
                if not isinstance(vdata, dict):
                    raise PromptValidationError(f"variant {key!r} must be an object")
                allowed = {"llm", "prompt", "notes", "system_prompt", "name"}
                if set(vdata) - allowed:
                    raise PromptValidationError(f"unknown variant fields in {key!r}: {sorted(set(vdata) - allowed)}")
                llm_raw = _expect_str(vdata.get("llm", vkey), f"variant {key!r}.llm", allow_empty=False)
                llm_norm_value, llm_norm = _normalize_legacy_slug(llm_raw, field="variant.llm")
                if llm_norm:
                    logger.warning(
                        "%s: normalized legacy variant llm %r -> %r on load (source file unchanged)",
                        path.name, llm_raw, llm_norm_value,
                    )
                variants[vkey] = LLMVariant(
                    llm=llm_norm_value,
                    prompt=_expect_str(vdata.get("prompt", ""), f"variant {key!r}.prompt"),
                    notes=_expect_str(vdata.get("notes", ""), f"variant {key!r}.notes"),
                    system_prompt=_expect_str(vdata.get("system_prompt", ""), f"variant {key!r}.system_prompt"),
                    name=_expect_str(vdata.get("name", ""), f"variant {key!r}.name"),
                )
            pid = _validate_slug(_expect_str(data.pop("id", path.stem), "id", allow_empty=False), field="id")
            category = _validate_slug(_expect_str(data.pop("category", ""), "category", allow_empty=False), field="category")
            p = Prompt(
                id=pid,
                title=_expect_str(data.pop("title", path.stem), "title", allow_empty=False),
                category=category,
                function=_expect_str(data.pop("function", "general") or "general", "function", allow_empty=False),
                description=_expect_str(data.pop("description", ""), "description"),
                context=_expect_str(data.pop("context", ""), "context"),
                source=_expect_str(data.pop("source", ""), "source"),
                tags=_expect_str_list(data.pop("tags", []), "tags"),
                variants=variants,
                expected_result=_expect_str(data.pop("expected_result", ""), "expected_result"),
                variables=_expect_str_list(data.pop("variables", []), "variables"),
            )
            # Reject unknown fields instead of silently injecting them
            if data:
                raise PromptValidationError(f"unknown fields: {sorted(data)}")
            p.variables = p.variables or p.detect_variables()
            return p
        except Exception as e:
            self._load_errors.append(f"{path.name}: {e}")
            logger.error("Failed to load %s: %s", path.name, e)
            return None

    def _load_prompt_md(self, path: Path, category: str) -> Prompt | None:
        try:
            return _parse_markdown_prompt(path, category)
        except Exception as exc:
            self._load_errors.append(f"{Path(path).name}: {exc}")
            logger.error("Failed to load markdown %s: %s", path, exc)
            return None

    # ── queries ──────────────────────────────────────────────

    @property
    def categories(self) -> list[Category]:
        return sorted(self._categories.values(), key=lambda c: c.name)

    @property
    def functions(self) -> list[str]:
        fns: set[str] = set()
        for p in self._prompts:
            if p.function:
                fns.add(p.function)
        return sorted(fns)

    @property
    def llms(self) -> list[str]:
        llms: set[str] = set()
        for p in self._prompts:
            llms |= set(p.variants.keys())
        return sorted(llms)

    @property
    def all_prompts(self) -> list[Prompt]:
        return list(self._prompts)

    @property
    def total_prompts(self) -> int:
        return len(self._prompts)

    @property
    def total_variants(self) -> int:
        return sum(len(p.variants) for p in self._prompts)

    def get_prompt(self, pid: str) -> Prompt | None:
        for p in self._prompts:
            if p.id == pid:
                return p
        return None

    def filter(
        self,
        category: str | None = None,
        function: str | None = None,
        llm: str | None = None,
        search: str | None = None,
        tags: list[str] | None = None,
    ) -> list[Prompt]:
        results = list(self._prompts)
        if category:
            wanted_cat = _fold_search(str(category))
            results = [p for p in results if _fold_search(p.category) == wanted_cat]
        if function:
            wanted_fn = _fold_search(str(function))
            results = [p for p in results if _fold_search(p.function) == wanted_fn]
        if llm:
            llm_key = str(llm).strip().lower()
            results = [p for p in results if llm_key in p.variants]
        if tags:
            wanted_tags = {_fold_search(t) for t in tags}
            results = [p for p in results if any(_fold_search(t) in wanted_tags for t in p.tags)]
        if search:
            sq = _fold_search(search)
            results = [
                p for p in results
                if sq in _fold_search(p.title)
                or sq in _fold_search(p.description)
                or sq in _fold_search(p.context)
                or any(sq in _fold_search(v.prompt) for v in p.variants.values())
            ]
        return results

    def stats(self) -> dict[str, int]:
        return {
            "total_prompts": self.total_prompts,
            "total_variants": self.total_variants,
            "categories": len(self._categories),
            "llms": len(self.llms),
            "functions": len(self.functions),
        }

    # ── migration ────────────────────────────────────────────

    @classmethod
    def migrate_markdown(cls, md_dir: Path, prompts_dir: Path) -> list[Prompt]:
        """Scan a directory of markdown prompts and write JSON to `prompts_dir`.

        v0.3.0: `prompts_dir` is actually used (previously ignored). Category is
        normalized/validated, identifiers are safe slugs, existing targets are
        refused before any write, and files created by this call are rolled
        back on write error. No library instance is built per file.
        """
        md_dir = Path(md_dir)
        raw_category = md_dir.name.lstrip("_")
        category = _slugify(raw_category, field="category")
        migrated: list[Prompt] = []
        for md_file in sorted(md_dir.iterdir()):
            if md_file.suffix != ".md" or md_file.name == "README.md":
                continue
            migrated.append(_parse_markdown_prompt(md_file, category))
        groups: dict[str, Prompt] = {}
        for p in migrated:
            base_id = re.sub(r"_(claude|gpt|gemini|mistral|groq|deepseek|openrouter|cerebras|copilot)$", "", p.id)
            p.id = _validate_slug(base_id, field="id")
            if base_id in groups:
                existing = groups[base_id]
                for k, v in p.variants.items():
                    if k not in existing.variants:
                        existing.variants[k] = v
                existing.tags = list(set(existing.tags + p.tags))
                existing.variables = list(set(existing.variables + p.variables))
            else:
                groups[base_id] = p
        result = list(groups.values())
        writable = Path(prompts_dir)
        ensure_dir(writable)
        staged: list[tuple[Prompt, Path]] = []
        for p in result:
            pid = _validate_slug(_slugify(p.id, field="id"), field="id")
            cat = _slugify(p.category, field="category")
            out_path = _resolve_within(writable, cat, f"{pid}.json")
            if out_path.exists():
                raise PromptValidationError(f"migrate_markdown refusing to overwrite existing: {out_path}")
            staged.append((p, out_path))
        created: list[Path] = []
        try:
            for p, out_path in staged:
                cls.save_prompt_json(p, writable, overwrite=False)
                created.append(out_path)
        except Exception:
            for w in created:
                try:
                    if w.exists():
                        w.unlink()
                except OSError:
                    pass
            raise
        return result

    @staticmethod
    def save_prompt_json(prompt: Prompt, prompts_dir: Path, *, overwrite: bool = False) -> None:
        """Serialize one prompt to `prompts_dir/<category>/<id>.json`.

        Atomic write + advisory lock via ``integrity.atomic_write_json``.
        ``overwrite=False`` refuses an existing file; atomicity is not a
        substitute for the caller's logical collision checks.

        The serialized identifiers are strictly validated after any accent
        folding applied upstream, and the write stays atomic + no-overwrite.
        """
        from promptforge.core.integrity import atomic_write_json

        prompts_dir = Path(prompts_dir)
        pid = _validate_slug(prompt.id, field="id")
        category = _validate_slug(prompt.category, field="category")
        cat_dir = _resolve_within(prompts_dir, category)
        cat_dir.mkdir(parents=True, exist_ok=True)
        data = {
            "id": pid,
            "title": prompt.title,
            "category": category,
            "function": prompt.function,
            "description": prompt.description,
            "context": prompt.context,
            "source": prompt.source,
            "tags": prompt.tags,
            "expected_result": prompt.expected_result,
            "variables": prompt.variables,
            "variants": {
                _validate_slug(k, field="variant key"): {
                    **{"llm": _validate_slug(v.llm, field="variant.llm")},
                    **({"name": v.name} if str(getattr(v, "name", "") or "").strip() else {}),
                    "prompt": v.prompt,
                    "notes": v.notes,
                    "system_prompt": v.system_prompt,
                }
                for k, v in prompt.variants.items()
            },
        }
        out_path = _resolve_within(cat_dir, f"{pid}.json")
        payload = json.dumps(data, indent=2, ensure_ascii=False)
        if len(payload.encode("utf-8")) > MAX_PROMPT_JSON_BYTES:
            # Keep the save-side guard identical to the load-side 2 MiB limit so
            # a too-large prompt is refused before writing, not only on reload.
            raise PromptValidationError(
                f"File too large: {out_path.name} ({len(payload.encode('utf-8'))} bytes > {MAX_PROMPT_JSON_BYTES} bytes maximum)"
            )
        atomic_write_json(out_path, data, overwrite=overwrite)

    def _prompts_dir(self) -> Path:
        """Writable prompts directory for saves/imports."""
        base = self.library_dir if self._single_dir_mode else self.user_library_dir
        return base / "prompts"

    @property
    def prompts_dir(self) -> Path:
        """Public path to the writable prompts directory."""
        return self._prompts_dir()

    @property
    def bundled_prompts_dir(self) -> Path:
        return self.bundled_library_dir / "prompts"

    def reload(self) -> None:
        """Reload prompts and categories from disk."""
        self._load()

    def get_load_errors(self) -> list[str]:
        """Return explicit load errors; never hide corrupted prompts silently."""
        return list(getattr(self, "_load_errors", []))

    def _backups_dir(self) -> Path:
        import os
        base = os.environ.get("PROMPTFORGE_BACKUP_DIR")
        if base:
            return Path(base).expanduser()
        # Keep backups next to the writable library (normally
        # ``<data>/backups``), never inside the program directory.
        return self.user_library_dir.parent / "backups"

    def _favorites_path(self) -> Path:
        # Normally ``<data>/favorites.json`` (sibling of ``<data>/library``).
        return self.user_library_dir.parent / "favorites.json"

    def load_favorites(self) -> set[str]:
        """Read favorites, failing loudly on a corrupt file (no silent reset)."""
        path = self._favorites_path()
        if not path.is_file():
            return set()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise PromptValidationError(f"cannot read favorites {path}: {exc}") from exc
        if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
            raise PromptValidationError(f"favorites must be a list of strings: {path}")
        return set(data)

    def save_favorites(self, favorites: set[str]) -> Path:
        """Atomically persist favorites, backing up any previous file."""
        from promptforge.core.integrity import atomic_write_json, backup_file
        path = self._favorites_path()
        if path.is_file():
            backup_file(path, self._backups_dir() / "favorites")
        atomic_write_json(path, sorted(favorites), overwrite=True)
        return path

    def add_favorites(self, favorites: set[str]) -> set[str]:
        """Merge favorites into the existing set without dropping any."""
        existing = self.load_favorites()
        merged = existing | set(favorites)
        if merged != existing:
            self.save_favorites(merged)
        return merged

    def save_prompt(self, prompt: Prompt, *, overwrite: bool = False, backup: bool = False) -> Prompt:
        """Save a prompt.

        v0.3.0: no silent creation. `overwrite=False` (default) refuses
        existing target/id. `overwrite=True` requires explicit caller intent;
        `backup=True` creates a restorable backup first. Use `replace_prompt`
        for editing/rename.
        """
        pid = _validate_slug(prompt.id, field="id")
        cat = _validate_slug(prompt.category, field="category")
        target_dir = self._prompts_dir()
        ensure_dir(target_dir)
        out_path = _resolve_within(target_dir, cat, f"{pid}.json")
        existing = self.get_prompt(pid)
        # Same id in two categories is ambiguous (two files, one visible). A new
        # category for an existing id is refused even with overwrite=True;
        # moving a prompt is the job of `replace_prompt`, which removes the old
        # file only after the new one is written successfully.
        if existing is not None and existing.category != cat and not out_path.is_file():
            raise PromptValidationError(
                f"prompt id '{pid}' already exists in category '{existing.category}'; "
                "refusing cross-category duplicate (use replace_prompt to move it)"
            )
        if not overwrite:
            if out_path.is_file() or existing is not None:
                raise PromptValidationError(
                    f"prompt id '{pid}' already exists; no silent overwrite"
                )
        elif out_path.is_file():
            from promptforge.core.integrity import backup_file
            backup_file(out_path, self._backups_dir())
        self.save_prompt_json(prompt, target_dir, overwrite=overwrite)
        self._load()
        return prompt

    def create_new_prompt(self, prompt: Prompt) -> Prompt:
        """Safe create: refuse any existing id/target; no silent rename."""
        return self.save_prompt(prompt, overwrite=False)

    def update_prompt(self, old_prompt: Prompt, new_prompt: Prompt) -> Prompt:
        """Safe update/edit alias for replace_prompt."""
        return self.replace_prompt(old_prompt, new_prompt)

    def replace_prompt(self, old_prompt: Prompt, prompt: Prompt) -> Prompt:
        """Explicit safe replacement. Refuse rename to an id used by another.

        Write replacement first; backup original; remove old writable only
        after successful write; never touch bundled read-only; no silent loss.
        """
        old_id = _validate_slug(old_prompt.id, field="id")
        old_cat = _validate_slug(old_prompt.category, field="category")
        new_id = _validate_slug(prompt.id, field="id")
        new_cat = _validate_slug(prompt.category, field="category")
        writable = self._prompts_dir()
        ensure_dir(writable)
        old_path = _resolve_within(writable, old_cat, f"{old_id}.json")
        new_path = _resolve_within(writable, new_cat, f"{new_id}.json")
        # Rename/move to an identifier owned by another prompt is refused.
        if old_path != new_path:
            existing = self.get_prompt(new_id)
            if existing is not None and not (existing.id == old_id and existing.category == old_cat):
                raise PromptValidationError(
                    f"rename collision: id '{new_id}' already exists; not replacing another prompt"
                )
            if new_path.is_file():
                raise PromptValidationError(
                    f"rename collision: target already exists: {new_path}"
                )
        # Backup original writable before replacing/removing it.
        if old_path.is_file():
            from promptforge.core.integrity import backup_file
            backup_file(old_path, self._backups_dir())
        # Write the replacement first, then remove the old file. Writing through
        # `save_prompt_json` avoids the cross-category guard in `save_prompt`
        # because here we own the explicit move/delete sequence.
        self.save_prompt_json(prompt, writable, overwrite=new_path.is_file())
        if old_path != new_path and old_path.is_file():
            old_path.unlink()
        self._load()
        return prompt

    def delete_prompt(self, prompt_id: str, category: str | None = None, *, backup: bool = True) -> bool:
        """Safe delete from writable library only.

        v0.3.0: refuse ambiguous duplicate id; backup before delete; reload and
        verify the writable file is gone; never delete bundled read-only assets.
        Deleting a user override can legitimately reveal a bundled prompt.
        """
        pid = _validate_slug(prompt_id, field="id")
        writable = self._prompts_dir()
        candidates: list[Path] = []
        if category is not None:
            cat = _validate_slug(category, field="category")
            path = _resolve_within(writable, cat, f"{pid}.json")
            if path.is_file():
                candidates.append(path)
        else:
            if writable.exists():
                for f in sorted(writable.rglob(f"{pid}.json")):
                    if f.is_file() and not f.is_symlink():
                        candidates.append(f)
        if not candidates:
            # bundled cannot be deleted from read-only assets
            if not self._single_dir_mode and self.bundled_prompts_dir.exists():
                for f in self.bundled_prompts_dir.rglob(f"{pid}.json"):
                    if f.is_file():
                        raise PromptValidationError(
                            f"Cannot delete bundled prompt '{pid}' from read-only assets; "
                            "override or hide in user library instead."
                        )
            return False
        if len(candidates) > 1:
            raise PromptValidationError(
                f"ambiguous duplicate id '{pid}' across {len(candidates)} files; specify category"
            )
        target = candidates[0]
        if backup:
            from promptforge.core.integrity import backup_file
            backup_file(target, self._backups_dir())
        target.unlink()
        self._load()
        # The only genuine failure is the writable file still existing (unlink
        # did not take effect). A same-id prompt in another category, or a
        # bundled read-only prompt revealed after deleting a user override, is
        # legitimate and is not reported as a failed delete.
        if target.exists():
            raise PromptValidationError(
                f"prompt '{pid}' still exists after delete: {target}"
            )
        return True

    def create_prompt(self, data: dict[str, Any]) -> Prompt:
        """Create a new prompt from a dict and save it."""
        if not isinstance(data, dict):
            raise PromptValidationError("prompt data must be a dict")
        payload = dict(data)
        variants = {}
        for k, v in payload.pop("variants", {}).items():
            if isinstance(v, dict):
                variants[_validate_slug(k, field="variant key")] = LLMVariant(**v)
            elif isinstance(v, LLMVariant):
                variants[_validate_slug(k, field="variant key")] = v
            else:
                raise PromptValidationError(f"variant {k!r} must be dict or LLMVariant")
        payload["id"] = _validate_slug(str(payload.get("id", "")), field="id")
        payload["category"] = _validate_slug(str(payload.get("category", "")), field="category")
        if "function" in payload and payload["function"] is not None:
            payload["function"] = str(payload["function"])
        p = Prompt(variants=variants, **payload)
        if not p.variables:
            p.variables = p.detect_variables()
        # Safe creation: no silent overwrite of existing id/target.
        self.save_prompt(p, overwrite=False)
        return p

    # ── export / import ───────────────────────────────────────

    def export_prompts(
        self, prompts: list[Prompt], output_dir: Path, fmt: str = "md", *, overwrite: bool = False,
    ) -> int:
        """Export a list of prompts to individual files. Returns count.

        v0.3.0: no silent overwrite. Prevalidate outputs; `overwrite=True`
        explicit; atomic write; no `.tmp` residue. Markdown/TXT are readable,
        NOT guaranteed lossless; use native JSON for backup.
        """
        if fmt not in {"md", "txt"}:
            raise PromptValidationError(f"unsupported export format: {fmt}")
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_root = output_dir.resolve()
        # Prevalidate every target before writing anything so a later collision
        # cannot leave a partially exported batch.
        staged: list[tuple[Path, str]] = []
        seen: set[Path] = set()
        for p in prompts:
            pid = _validate_slug(p.id, field="id")
            for llm_key, v in p.variants.items():
                llm_slug = _validate_slug(llm_key, field="variant key")
                ext = ".md" if fmt == "md" else ".txt"
                target = _resolve_within(output_root, f"{pid}_{llm_slug}{ext}")
                if target in seen:
                    raise PromptValidationError(f"export collision within batch: {target.name}")
                seen.add(target)
                if target.exists() and not overwrite:
                    raise PromptValidationError(f"refusing to overwrite existing export: {target}")
                # Shared, round-trippable rendering (see render_prompt_markdown).
                content = render_prompt_markdown(p, v)
                staged.append((target, content))
        from promptforge.core.integrity import atomic_write_text
        for target, content in staged:
            atomic_write_text(target, content, overwrite=overwrite)
        return len(staged)

    def import_markdown(self, path: Path, category: str | None = None) -> Prompt:
        """Import a single markdown file as a prompt.

        v0.3.0: explicit invalid UTF-8 `PromptValidationError` (not `None`);
        anti-collision before any write (PR6/M4 + v0.3.0); no silent overwrite;
        no partial write; Markdown is NOT a full-fidelity native backup.
        """
        path = Path(path)
        if not path.is_file():
            raise PromptValidationError(f"import file not found: {path}")
        raw_category = category or path.parent.name.lstrip("_") or "imported"
        cat = _slugify(raw_category, field="category")
        p = _parse_markdown_prompt(path, cat)
        # `_parse_markdown_prompt` already accent-folds the filename id; do NOT
        # overwrite it with a non-folding regex (French filenames stay readable).
        pid = p.id
        out_path = _resolve_within(self._prompts_dir(), p.category, f"{pid}.json")
        existing = self.get_prompt(pid)
        if out_path.is_file() or existing is not None:
            raise PromptValidationError(
                f"import collision: id '{pid}' already exists in category "
                f"'{p.category}'; existing prompt not overwritten"
            )
        self.save_prompt(p, overwrite=False)
        return p

    def import_markdown_many(self, paths: list[Path], category: str | None = None) -> list[Prompt]:
        """Atomic-ish multi-file Markdown import with prevalidation + rollback.

        Phase 1 pre-read + validate all + collision check (no writes).
        Phase 2 write new files only; on any error rollback files created in
        this call; pre-existing prompts never touched; no silent partial.
        NOT inter-process atomic; no full Markdown fidelity.
        """
        paths = [Path(p) for p in paths]
        writable = self._prompts_dir()
        ensure_dir(writable)
        staged: list[tuple[Prompt, Path]] = []
        seen: set[tuple[str, str]] = set()
        # Phase 1: prevalidate everything before any write
        for path in paths:
            if not path.is_file():
                raise PromptValidationError(f"import file not found: {path}")
            raw_category = category or path.parent.name.lstrip("_") or "imported"
            cat = _slugify(raw_category, field="category")
            p = _parse_markdown_prompt(path, cat)
            # accent-folded id from _parse_markdown_prompt; don't overwrite it
            pid = p.id
            key = (p.category, pid)
            if key in seen:
                raise PromptValidationError(f"batch collision: duplicate id+category {key!r}")
            seen.add(key)
            out_path = _resolve_within(writable, p.category, f"{pid}.json")
            if out_path.is_file() or self.get_prompt(pid) is not None:
                raise PromptValidationError(
                    f"import collision: id '{pid}' already exists; nothing written in batch"
                )
            staged.append((p, out_path))
        # Phase 2: write new files only; rollback created on failure
        created: list[Path] = []
        try:
            for p, out_path in staged:
                self.save_prompt_json(p, writable, overwrite=False)
                created.append(out_path)
            self._load()
            return [p for p, _ in staged]
        except Exception:
            for w in created:
                try:
                    if w.exists():
                        w.unlink()
                except OSError:
                    pass
            self._load()
            raise

    def export_native_json(self, prompts: list[Prompt], output_dir: Path, *, favorites: set[str] | None = None,
                           overwrite: bool = False, single_file: Path | None = None) -> int:
        """Native versioned JSON export; no silent overwrite; no `.tmp`."""
        from promptforge.core.integrity import atomic_write_json
        from promptforge.core.native_json import prompt_to_native
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        favs = favorites or set()
        natives = [prompt_to_native(p, favorites=favs) for p in prompts]
        if single_file is not None:
            target = Path(single_file)
            payload = {"schema_version": 1, "kind": "promptforge-native-json-bundle", "prompts": natives, "favorites": sorted(favs)}
            if target.exists() and not overwrite:
                raise PromptValidationError(f"refusing to overwrite existing export: {target}")
            atomic_write_json(target, payload, overwrite=overwrite)
            return len(natives)
        staged: list[tuple[Path, dict[str, Any]]] = []
        seen: set[Path] = set()
        for p, native in zip(prompts, natives, strict=True):
            pid = _validate_slug(p.id, field="id")
            target = _resolve_within(output_dir, f"{pid}.json")
            if target in seen:
                raise PromptValidationError(f"native export collision within batch: {target.name}")
            seen.add(target)
            if target.exists() and not overwrite:
                raise PromptValidationError(f"refusing to overwrite existing export: {target}")
            staged.append((target, native))
        for target, native in staged:
            atomic_write_json(target, native, overwrite=overwrite)
        return len(staged)

    def import_native_json(self, path: Path) -> tuple[Prompt, set[str]]:
        """Import native JSON with strict validation + collision protection.

        Favorites are validated *before* the prompt is written and then merged
        (never replace an existing favorite). A corrupt favorites file aborts
        the import instead of being silently reset.
        """
        from promptforge.core.native_json import validate_native_json
        p, favs = validate_native_json(Path(path))
        self.load_favorites()  # fail early on a corrupt favorites file
        out_path = _resolve_within(self._prompts_dir(), p.category, f"{p.id}.json")
        if out_path.is_file() or self.get_prompt(p.id) is not None:
            raise PromptValidationError(
                f"import collision: id '{p.id}' already exists; existing prompt not overwritten"
            )
        self.save_prompt(p, overwrite=False)
        if favs:
            self.add_favorites(favs)
        return p, favs

    def import_native_json_bundle(self, path: Path) -> tuple[list[Prompt], set[str]]:
        """Import a `promptforge-native-json-bundle` safely (prevalidate + rollback)."""
        from promptforge.core.native_json import MAX_NATIVE_JSON_BYTES, native_bundle_to_prompts
        path = Path(path)
        if not path.is_file():
            raise PromptValidationError(f"native bundle not found: {path}")
        try:
            size = path.stat().st_size
        except OSError as exc:
            raise PromptValidationError(f"cannot read native bundle: {path}") from exc
        if size > MAX_NATIVE_JSON_BYTES:
            raise PromptValidationError(
                f"File too large: {path.name} ({size} bytes > {MAX_NATIVE_JSON_BYTES} bytes maximum)"
            )
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise PromptValidationError(f"invalid UTF-8 in {path}: {exc}") from exc
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise PromptValidationError(f"invalid JSON in {path}: {exc}") from exc
        prompts, favs = native_bundle_to_prompts(data)
        self.load_favorites()  # fail early on a corrupt favorites file
        # prevalidate collisions before any write: within the bundle and against
        # the live library. Nothing is written until every prompt is accepted.
        seen: set[str] = set()
        for p in prompts:
            if p.id in seen:
                raise PromptValidationError(
                    f"bundle contains duplicate id '{p.id}'; nothing written in bundle"
                )
            seen.add(p.id)
            out_path = _resolve_within(self._prompts_dir(), p.category, f"{p.id}.json")
            if out_path.is_file() or self.get_prompt(p.id) is not None:
                raise PromptValidationError(f"import collision: id '{p.id}' already exists; nothing written in bundle")
        created: list[Path] = []
        try:
            for p in prompts:
                self.save_prompt_json(p, self._prompts_dir(), overwrite=False)
                created.append(_resolve_within(self._prompts_dir(), p.category, f"{p.id}.json"))
            if favs:
                self.add_favorites(favs)
            self._load()
            return prompts, favs
        except Exception:
            for w in created:
                try:
                    if w.exists():
                        w.unlink()
                except OSError:
                    pass
            self._load()
            raise

    def backup_library(self, label: str | None = None) -> Path:
        """Create a restorable backup of writable library + favorites.

        Favorites are copied verbatim into the backup root (with a SHA256 side
        file); prompts are listed in ``manifest.json``. Backups are never
        overwritten: a numeric suffix is used instead.
        """
        import shutil

        from promptforge.core.integrity import atomic_write_json, sha256_file
        root = self._prompts_dir()
        backup_root = self._backups_dir() / (label or "library")
        n = 1
        base = backup_root
        while backup_root.exists():
            n += 1
            backup_root = Path(str(base) + f".{n}")
        backup_root.mkdir(parents=True, exist_ok=True)
        if root.exists():
            shutil.copytree(root, backup_root / "prompts", dirs_exist_ok=True)
        fav_src = self._favorites_path()
        if fav_src.is_file():
            shutil.copy2(fav_src, backup_root / "favorites.json")
            (backup_root / "favorites.sha256").write_text(
                sha256_file(backup_root / "favorites.json") + "\n", encoding="ascii"
            )
        # integrity manifest (atomic write: a torn manifest would look corrupt)
        items = []
        if (backup_root / "prompts").exists():
            for f in sorted((backup_root / "prompts").rglob("*.json")):
                items.append({"relpath": f.relative_to(backup_root / "prompts").as_posix(), "sha256": sha256_file(f), "size": f.stat().st_size})
        atomic_write_json(backup_root / "manifest.json", items, overwrite=False)
        return backup_root

    def restore_library(self, backup_dir: Path, *, restore_into: Path | None = None) -> Path:
        """Restore backup prompts; never overwrite live originals silently.

        Restores into `restore_into` (or a fresh dir), NOT silently into the
        current live library; verifies the SHA manifest and the favorites hash
        when present. A backed-up ``favorites.json`` is copied alongside the
        restored category directories for recovery. No live data is deleted.

        **No partial restore (Phase B / no silent data loss):** the backup is
        fully verified *before* touching anything; restoration is staged into
        an isolated sibling temp directory; staged integrity is re-verified;
        only then is it swapped to `target`. If staging or the swap fails, any
        partial output is removed (rollback) and `target` is left as it was.
        Manifest `relpath`s are constrained to `prompts_src` (`_resolve_within`);
        symlinks in the backup are not followed. A failed restore never leaves
        a partially-populated `target`. (A rename-based swap is not claimed as
        an absolute cross-filesystem/Windows transaction; see docs.)
        """
        import shutil
        import uuid

        from promptforge.core.integrity import sha256_file

        backup_dir = Path(backup_dir)
        prompts_src = backup_dir / "prompts"
        if not prompts_src.exists():
            raise PromptValidationError(f"backup has no prompts dir: {backup_dir}")
        # verify manifest if present (paths contained; no symlink escape)
        manifest = backup_dir / "manifest.json"
        manifest_items: list[dict[str, Any]] = []
        if manifest.is_file():
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise PromptValidationError("backup manifest must be a list")
            for item in data:
                rel = item["relpath"]
                p = _resolve_within(prompts_src, rel)
                if not p.is_file() or sha256_file(p) != item["sha256"]:
                    raise PromptValidationError(f"backup integrity check failed: {rel}")
                manifest_items.append(item)
        fav_src = backup_dir / "favorites.json"
        fav_hash = backup_dir / "favorites.sha256"
        if fav_src.is_file() and fav_hash.is_file():
            if sha256_file(fav_src) != fav_hash.read_text(encoding="ascii").strip():
                raise PromptValidationError("backup favorites integrity check failed")

        target = Path(restore_into) if restore_into else (self._backups_dir() / "restores" / backup_dir.name)
        if target.exists():
            raise PromptValidationError(f"restore target already exists; refusing to overwrite: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        staging = target.parent / f".{target.name}.restoring.{uuid.uuid4().hex}"

        def _wipe(p: Path) -> None:
            try:
                if p.exists() or p.is_symlink():
                    if p.is_dir() and not p.is_symlink():
                        shutil.rmtree(p, ignore_errors=True)
                    else:
                        p.unlink(missing_ok=True)
            except OSError:
                pass

        try:
            # 1) Stage into isolated temp (don't touch `target`).
            staging.mkdir(parents=True, exist_ok=False)
            # don't follow symlinks; copy contents only
            for child in sorted(prompts_src.iterdir()):
                if child.is_symlink():
                    raise PromptValidationError(f"backup contains symlink, refusing: {child.name}")
                if child.is_dir():
                    shutil.copytree(child, staging / child.name, symlinks=False, dirs_exist_ok=False)
                else:
                    shutil.copy2(child, staging / child.name)
            # 2) Re-verify staged integrity against the manifest before swap.
            for item in manifest_items:
                p = _resolve_within(staging, item["relpath"])
                if not p.is_file() or sha256_file(p) != item["sha256"]:
                    raise PromptValidationError(f"staged restore integrity check failed: {item['relpath']}")
            if fav_src.is_file():
                shutil.copy2(fav_src, staging / "favorites.json")
            # 3) Controlled swap: move staging -> target (target must not exist).
            os.replace(staging, target)
            return target
        except Exception:
            # Rollback: remove any partial staged output and any partial target.
            _wipe(staging)
            _wipe(target)
            raise
