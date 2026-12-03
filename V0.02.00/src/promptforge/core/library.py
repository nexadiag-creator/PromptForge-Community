from __future__ import annotations

import json
import logging
import os
import re
import uuid
from pathlib import Path

from promptforge.core.models import (
    _RESERVED_ATTRS,
    FUNCTION_CHOICES,
    Category,
    LLMVariant,
    Prompt,
)
from promptforge.core.paths import ensure_dir, user_data_dir

logger = logging.getLogger(__name__)

_SLUG_RE = re.compile(r"^[a-z0-9_-]+$")
_MAX_SLUG_LEN = 128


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
    return slug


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
    """Locate the assets/library/ directory relative to this package."""
    p = Path(__file__).resolve().parent.parent / "assets" / "library"
    if p.is_dir():
        return p
    alt = Path.cwd() / "library"
    if alt.is_dir():
        return alt
    alt2 = Path.cwd() / "assets" / "library"
    if alt2.is_dir():
        return alt2
    logger.warning("Library directory not found at %s, falling back", p)
    return p


class PromptLibrary:
    def __init__(self, library_dir: Path | None = None, user_library_dir: Path | None = None):
        self.bundled_library_dir = _find_library_dir()
        explicit = library_dir is not None
        if user_library_dir is not None:
            self.user_library_dir = Path(user_library_dir)
        elif explicit:
            # Backward compatibility: explicit library_dir is writable single-dir mode.
            self.user_library_dir = Path(library_dir)
        else:
            self.user_library_dir = user_data_dir() / "library"
        self._single_dir_mode = explicit and user_library_dir is None
        # library_dir is the writable/effective library dir for backward compatibility.
        self.library_dir = Path(library_dir) if explicit else self.user_library_dir
        self._prompts: list[Prompt] = []
        self._categories: dict[str, Category] = {}
        self._load()

    # ── loading ──────────────────────────────────────────────

    def _load(self):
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

    def _load_from_dir(self, library_dir: Path, override: bool = False):
        if not library_dir.is_dir():
            if not override:
                logger.error("Library dir does not exist: %s", library_dir)
            return
        manifest = library_dir / "categories.json"
        if manifest.is_file():
            self._load_categories(manifest, override=override)
        else:
            self._load_categories_fs(library_dir, override=override)
        prompts_dir = library_dir / "prompts"
        if prompts_dir.is_dir():
            self._load_prompts_dir(prompts_dir, override=override)

    def _load_categories(self, path: Path, override: bool = False):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            for entry in data:
                c = Category(**entry)
                if override or c.id not in self._categories:
                    self._categories[c.id] = c
        except Exception as exc:
            logger.warning("Failed to load categories.json: %s", exc)
            self._load_categories_fs(path.parent, override=override)

    def _load_categories_fs(self, library_dir: Path | None = None, override: bool = False):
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

    def _load_prompts_dir(self, prompts_dir: Path, override: bool = False):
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
                existing_idx = next((i for i, ep in enumerate(self._prompts) if ep.id == p.id), None)
                if existing_idx is not None:
                    if override:
                        self._prompts[existing_idx] = p
                    else:
                        logger.warning("Duplicate prompt id %s ignored from %s", p.id, f)
                else:
                    self._prompts.append(p)

    def _load_prompt_json(self, path: Path) -> Prompt | None:
        # Limite de taille : 2 Mo maximum pour éviter le Dénie de Service.
        # The check lives inside the try block so an oversized file is recorded
        # as a load error instead of aborting the whole library load.
        max_size = 2 * 1024 * 1024  # 2 Mo
        try:
            size = path.stat().st_size
            if size > max_size:
                raise PromptValidationError(
                    f"File too large: {path.name} ({size} bytes > {max_size} bytes maximum)"
                )
            data = json.loads(path.read_text(encoding="utf-8"))
            variants: dict[str, LLMVariant] = {}
            for key, vdata in data.pop("variants", {}).items():
                variants[key] = LLMVariant(**vdata)
            pid = _validate_slug(str(data.pop("id", path.stem)), field="id")
            category = _validate_slug(str(data.pop("category", "")), field="category")
            p = Prompt(
                id=pid,
                title=data.pop("title", path.stem),
                category=category,
                function=str(data.pop("function", "general") or "general"),
                description=data.pop("description", ""),
                context=data.pop("context", ""),
                source=data.pop("source", ""),
                tags=data.pop("tags", []),
                variants=variants,
                expected_result=data.pop("expected_result", ""),
                variables=data.pop("variables", []),
            )
            # Reject unknown fields instead of silently injecting them
            if data:
                unknown = [k for k in data if k not in _RESERVED_ATTRS]
                if unknown:
                    logger.warning("Unknown fields in %s: %s", path.name, unknown)
            p.variables = p.variables or p.detect_variables()
            return p
        except Exception as e:
            self._load_errors.append(f"{path.name}: {e}")
            logger.error("Failed to load %s: %s", path.name, e)
            return None

    def _load_prompt_md(self, path: Path, category: str) -> Prompt | None:
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as exc:
            logger.warning("Failed to read markdown %s: %s", path.name, exc)
            return None
        title_m = re.search(r"^# (.+)", text, re.MULTILINE)
        title = title_m.group(1) if title_m else path.stem.replace("_", " ").title()
        source_m = re.search(r"\*\*Source :\*\*\s*(.+)", text)
        source = source_m.group(1) if source_m else ""
        context_m = re.search(r"\*\*Contexte :\*\*\s*(.+)", text)
        context = context_m.group(1) if context_m else ""
        prompt_m = re.search(
            r"^## Prompt[^\n]*\n(.*?)(?=^## (?:Résultat attendu|Expected Result)|\Z)",
            text,
            re.MULTILINE | re.DOTALL | re.IGNORECASE,
        )
        prompt_text = prompt_m.group(1).strip() if prompt_m else text
        result_m = re.search(
            r"^## (?:Résultat attendu|Expected Result)\s*\n(.+?)(?=^## |\Z)",
            text,
            re.MULTILINE | re.DOTALL | re.IGNORECASE,
        )
        expected = result_m.group(1).strip() if result_m else ""
        tags: list[str] = []
        function = "general"
        llm = "claude"

        stem_lower = path.stem.lower()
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
        if "review" in stem_lower or "revue" in stem_lower:
            function = "review"
            if "review" not in tags:
                tags.append("review")
        if "security" in stem_lower or "securite" in stem_lower:
            function = "secure"
            tags.append("security")

        words = path.stem.lower().replace("_", " ").replace("-", " ").split()
        for w in words:
            if w in FUNCTION_CHOICES and w not in tags:
                tags.append(w)

        pid = path.stem

        p = Prompt(
            id=pid,
            title=title,
            category=category,
            function=function,
            description=context[:120] if context else title,
            context=context,
            source=source,
            tags=list(set(tags)),
            expected_result=expected,
        )
        p.variants[llm] = LLMVariant(llm=llm, prompt=prompt_text, notes=f"Migrated from {path.name}")
        p.variables = p.detect_variables()
        return p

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
            results = [p for p in results if p.category == category]
        if function:
            results = [p for p in results if p.function == function]
        if llm:
            llm_key = str(llm).strip().lower()
            results = [p for p in results if llm_key in p.variants]
        if tags:
            results = [p for p in results if any(t in p.tags for t in tags)]
        if search:
            sq = search.lower()
            results = [
                p for p in results
                if sq in p.title.lower()
                or sq in p.description.lower()
                or sq in p.context.lower()
                or any(sq in v.prompt.lower() for v in p.variants.values())
            ]
        return results

    def stats(self) -> dict:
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
        """Scan a directory of markdown prompts and write JSON files to prompts_dir."""
        migrated: list[Prompt] = []
        for md_file in sorted(md_dir.iterdir()):
            if md_file.suffix != ".md" or md_file.name == "README.md":
                continue
            category = md_dir.name.lstrip("_")
            lib = cls()
            p = lib._load_prompt_md(md_file, category)
            if not p:
                continue
            migrated.append(p)
        groups: dict[str, Prompt] = {}
        for p in migrated:
            base_id = re.sub(r"_(claude|gpt|gemini|mistral|groq|deepseek|openrouter|cerebras|copilot)$", "", p.id)
            p.id = base_id
            if base_id in groups:
                existing = groups[base_id]
                for k, v in p.variants.items():
                    if k not in existing.variants:
                        existing.variants[k] = v
                existing.tags = list(set(existing.tags + p.tags))
                existing.variables = list(set(existing.variables + p.variables))
            else:
                groups[base_id] = p
        return list(groups.values())

    def save_prompt_json(self, prompt: Prompt, prompts_dir: Path):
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
                    "llm": _validate_slug(v.llm, field="variant.llm"),
                    "prompt": v.prompt,
                    "notes": v.notes,
                    "system_prompt": v.system_prompt,
                }
                for k, v in prompt.variants.items()
            },
        }
        out_path = _resolve_within(cat_dir, f"{pid}.json")
        # Utiliser un nom de fichier temporaire unique pour éviter les collisions d'écriture concurrentes
        tmp_path = out_path.with_name(f".{out_path.name}.tmp.{uuid.uuid4().hex[:8]}")
        try:
            tmp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            tmp_path.replace(out_path)
        finally:
            if tmp_path.is_file():
                tmp_path.unlink(missing_ok=True)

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

    def save_prompt(self, prompt: Prompt):
        """Save a prompt to JSON in the writable library and reload."""
        target_dir = self._prompts_dir()
        ensure_dir(target_dir)
        self.save_prompt_json(prompt, target_dir)
        self._load()
        return prompt

    def replace_prompt(self, old_prompt: Prompt, prompt: Prompt) -> Prompt:
        """Write the replacement first, then remove the old writable file.

        This avoids deleting the original when validation or writing fails, and
        never tries to remove read-only bundled prompts.
        """
        self.save_prompt(prompt)
        try:
            old_id = _validate_slug(old_prompt.id, field="id")
            old_cat = _validate_slug(old_prompt.category, field="category")
            new_id = _validate_slug(prompt.id, field="id")
            new_cat = _validate_slug(prompt.category, field="category")
            writable = self._prompts_dir()
            old_path = _resolve_within(writable, old_cat, f"{old_id}.json")
            new_path = _resolve_within(writable, new_cat, f"{new_id}.json")
        except PromptValidationError:
            return prompt
        if old_path != new_path and old_path.is_file():
            old_path.unlink()
            self._load()
        return prompt

    def delete_prompt(self, prompt_id: str) -> bool:
        """Delete a prompt by ID from writable library. Returns True if deleted."""
        pid = _validate_slug(prompt_id, field="id")
        p = self.get_prompt(pid)
        if not p:
            return False
        category = _validate_slug(p.category, field="category")
        writable = self._prompts_dir()
        try:
            path = _resolve_within(writable, category, f"{pid}.json")
        except PromptValidationError:
            return False
        if path.is_file():
            path.unlink()
            self._load()
            return True
        # In layered mode, a bundled prompt cannot be deleted from read-only assets.
        if not self._single_dir_mode:
            bundled_path = _resolve_within(self.bundled_prompts_dir, category, f"{pid}.json")
            if bundled_path.is_file():
                raise PromptValidationError(
                    f"Cannot delete bundled prompt '{pid}' from read-only assets; "
                    "override or hide in user library instead."
                )
        return False

    def create_prompt(self, data: dict) -> Prompt:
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
        self.save_prompt_json(p, self._prompts_dir())
        self._load()
        return p

    # ── export / import ───────────────────────────────────────

    def export_prompts(
        self, prompts: list[Prompt], output_dir: Path, fmt: str = "md",
    ) -> int:
        """Export a list of prompts to individual files. Returns count."""
        if fmt not in {"md", "txt"}:
            raise PromptValidationError(f"unsupported export format: {fmt}")
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_root = output_dir.resolve()
        count = 0
        for p in prompts:
            pid = _validate_slug(p.id, field="id")
            for llm_key, v in p.variants.items():
                llm_slug = _validate_slug(llm_key, field="variant key")
                lines = [f"# {p.title} ({llm_slug})\n"]
                if p.description:
                    lines.append(f"> {p.description}\n")
                lines.append(v.prompt)
                if v.system_prompt:
                    lines.append(f"\n**System Prompt:**\n{v.system_prompt}")
                if v.notes:
                    lines.append(f"\n**Notes:**\n{v.notes}")
                if p.expected_result:
                    lines.append(f"\n\n---\n## Expected Result\n{p.expected_result}")
                ext = ".md" if fmt == "md" else ".txt"
                fname = f"{pid}_{llm_slug}{ext}"
                target = _resolve_within(output_root, fname)
                target.write_text("\n".join(lines), encoding="utf-8")
                count += 1
        return count

    def import_markdown(self, path: Path, category: str | None = None) -> Prompt | None:
        """Import a single markdown file as a prompt."""
        path = Path(path)
        if not path.is_file():
            raise PromptValidationError(f"import file not found: {path}")
        raw_category = category or path.parent.name.lstrip("_") or "imported"
        cat = _validate_slug(raw_category.lower().replace(" ", "_").replace("-", "_"), field="category")
        p = self._load_prompt_md(path, cat)
        if p:
            safe_id = re.sub(r"[^a-z0-9_-]+", "_", path.stem.lower()).strip("_")
            pid = _validate_slug(safe_id or "imported_prompt", field="id")
            p.id = pid
            # Collision safety: never silently overwrite an existing prompt.
            # Atomic `.tmp -> .replace` in save_prompt_json is not logical
            # protection; check before any write and refuse explicitly.
            out_path = _resolve_within(self._prompts_dir(), p.category, f"{pid}.json")
            existing = self.get_prompt(pid)
            if out_path.is_file() or existing is not None:
                raise PromptValidationError(
                    f"import collision: id '{pid}' already exists in category "
                    f"'{p.category}'; existing prompt not overwritten"
                )
            self.save_prompt(p)
        return p
