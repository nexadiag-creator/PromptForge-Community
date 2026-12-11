#!/usr/bin/env python3
"""PromptForge - CLI prompt engineering toolkit."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys
from pathlib import Path
from typing import Any

from rich import box
from rich.console import Console
from rich.markup import escape as _esc
from rich.panel import Panel
from rich.prompt import Prompt as RichPrompt
from rich.syntax import Syntax
from rich.table import Table

from promptforge import PromptLibrary, __version__, i18n
from promptforge.core.models import LLM_CHOICES, Prompt
from promptforge.generator import LEVELS, generate

console = Console()


def _silence_broken_pipe() -> None:
    """Prevent Python/Rich from emitting a noisy traceback on closed pipes."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is None:
            continue
        with contextlib.suppress(Exception):
            stream.flush()
    with contextlib.suppress(OSError):
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, 1)
        os.close(devnull)
    with contextlib.suppress(Exception):
        sys.stdout = None  # type: ignore[assignment]


def _resolve_category_ids(library: PromptLibrary, value: str | None) -> list[str] | None:
    """Resolve a CLI category argument to exact category IDs."""
    if not value:
        return None
    needle = value.strip().lower()
    ids = {
        category.id
        for category in library.categories
        if category.id.lower() == needle or category.name.lower() == needle
    }
    return sorted(ids) if ids else [value.strip()]


def _normalize_function(value: str | None) -> str | None:
    return value.strip().lower() if value else None


def _render_prompt(p: Prompt, llm: str | None = None, show_source: bool = False) -> None:
    variant = p.best_variant(llm)
    if not variant:
        return
    title = f"[bold cyan]{_esc(p.title)}[/]  [dim]({_esc(p.category)} / {_esc(p.function)})[/]"
    header = Panel(
        f"[dim]LLM:[/] [white]{_esc(variant.llm.capitalize())}[/]  "
        f"[dim]ID:[/] [white]{_esc(p.id)}[/]"
        + (f"\n[dim]{_esc(p.description)}[/]" if p.description else ""),
        title=title,
        border_style="cyan",
    )
    console.print(header)
    console.print(Syntax(variant.prompt, "markdown", theme="monokai", word_wrap=True))
    if p.expected_result:
        console.print(f"\n[bold yellow]Expected Result:[/]\n{_esc(p.expected_result)}")
    if show_source and p.source:
        console.print(f"\n[dim]Source: {_esc(p.source)}[/]")
    console.print()


def cmd_list(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    cats = lib.categories

    cat_ids = _resolve_category_ids(lib, args.category) or [c.id for c in cats]
    function = _normalize_function(args.function)

    if args.llm:
        llm = args.llm.lower().strip()
    else:
        llm = None

    table = Table(
        title=f"PromptForge — {lib.total_prompts} prompts",
        box=box.ROUNDED,
        header_style="bold cyan",
        expand=True,
    )
    table.add_column("Title", style="white", overflow="ellipsis", ratio=4, min_width=16)
    table.add_column("Category", style="dim", no_wrap=True, min_width=8)
    table.add_column("Function", style="dim", no_wrap=True, min_width=8)
    table.add_column("LLMs", style="blue", overflow="ellipsis", ratio=2, min_width=8)
    table.add_column("Variants", justify="right", style="green", no_wrap=True, min_width=3)

    for cid in cat_ids:
        prompts = lib.filter(category=cid, function=function, llm=llm)
        for p in prompts:
            llm_list = ", ".join(k.capitalize() for k in p.variants)
            table.add_row(
                _esc(p.title),
                _esc(cid.replace("_", " ").title()),
                _esc(p.function.capitalize() if p.function else "-"),
                _esc(llm_list),
                str(len(p.variants)),
            )

    console.print(table)


def cmd_show(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    if args.id:
        p = lib.get_prompt(args.id)
        if p:
            _render_prompt(p, args.llm, show_source=True)
        else:
            console.print(f"[red]Prompt '{_esc(args.id or '')}' not found.[/]")
            sys.exit(1)
        return

    prompts = lib.filter(category=args.category, llm=args.llm)

    if not prompts:
        console.print("[yellow]No prompts found.[/]")
        return

    for p in prompts:
        _render_prompt(p, args.llm)


def cmd_search(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    results = lib.filter(search=args.query)
    if not results:
        console.print(f"[yellow]No results for '{_esc(args.query)}'.[/]")
        return

    console.print(f"[bold]{len(results)}[/] result(s) for [cyan]'{_esc(args.query)}'[/]\n")
    table = Table(box=box.SIMPLE, header_style="bold", expand=True)
    table.add_column("ID", style="dim", no_wrap=True, min_width=8)
    table.add_column("Title", style="white", overflow="ellipsis", ratio=4, min_width=16)
    table.add_column("Category", style="dim", no_wrap=True, min_width=8)
    table.add_column("Function", style="dim", no_wrap=True, min_width=8)
    for p in results:
        table.add_row(_esc(p.id), _esc(p.title), _esc(p.category), _esc(p.function))
    console.print(table)


def cmd_export(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    category_ids = _resolve_category_ids(lib, args.category)
    function = _normalize_function(args.function)
    if category_ids:
        prompts = []
        for category_id in category_ids:
            prompts.extend(
                lib.filter(
                    category=category_id,
                    function=function,
                    llm=args.llm,
                    search=args.search,
                )
            )
    else:
        prompts = lib.filter(
            function=function,
            llm=args.llm,
            search=args.search,
        )

    out = Path(args.output)
    try:
        count = lib.export_prompts(prompts, out, fmt=args.format, overwrite=getattr(args, "overwrite", False))
    except Exception as exc:
        console.print(f"[red]Export error:[/] {_esc(str(exc))}")
        sys.exit(1)
    console.print(f"[green]Exported {count} file(s) to {out.resolve()}[/]")
    if str(getattr(args, "format", "md")) == "md":
        console.print("[yellow]Note:[/] Markdown export is for reading/sharing and is not fully reversible (id/tags/function/source/expected result may be lost on import; variants become separate prompts).")


def cmd_import(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    path = Path(args.file)
    if not path.is_file():
        console.print(f"[red]File not found: {_esc(str(path))}[/]")
        sys.exit(1)

    try:
        p = lib.import_markdown(path, args.category)
    except Exception as exc:
        console.print(f"[red]Import error:[/] {_esc(str(exc))}")
        sys.exit(1)
    if p:
        console.print(f"[green]Imported '{_esc(p.title)}' (ID: {_esc(p.id)})[/]")
    else:
        console.print("[red]Failed to import file.[/]")
        sys.exit(1)


def cmd_json_export(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    try:
        prompts = lib.filter()
        count = lib.export_native_json(
            prompts,
            Path(args.output),
            favorites=lib.load_favorites(),
            overwrite=getattr(args, "overwrite", False),
            single_file=Path(args.file) if getattr(args, "file", None) else None,
        )
    except Exception as exc:
        console.print(f"[red]JSON export error:[/] {_esc(str(exc))}")
        sys.exit(1)
    console.print(f"[green]Exported {count} native JSON prompt(s) to {Path(args.output).resolve()}[/]")


def cmd_json_import(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    path = Path(args.file)
    try:
        from promptforge.core.native_json import MAX_NATIVE_JSON_BYTES

        if path.is_file() and path.stat().st_size > MAX_NATIVE_JSON_BYTES:
            raise ValueError(
                f"File too large: {path.name} ({path.stat().st_size} bytes > {MAX_NATIVE_JSON_BYTES} bytes maximum)"
            )
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)
        kind = data.get("kind") if isinstance(data, dict) else None
        if kind == "promptforge-native-json-bundle":
            prompts, favs = lib.import_native_json_bundle(path)
            console.print(
                f"[green]Imported native JSON bundle: {len(prompts)} prompt(s); "
                f"favorites={sorted(favs)}[/]"
            )
        else:
            p, favs = lib.import_native_json(path)
            console.print(
                f"[green]Imported native JSON '{_esc(p.title)}' (ID: {_esc(p.id)}); "
                f"favorites={_esc(str(sorted(favs)))}[/]"
            )
    except Exception as exc:
        console.print(f"[red]JSON import error:[/] {_esc(str(exc))}")
        sys.exit(1)


def cmd_import_markdown(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    try:
        p = lib.import_markdown(Path(args.file), args.category)
    except Exception as exc:
        console.print(f"[red]Import error:[/] {_esc(str(exc))}")
        sys.exit(1)
    console.print(f"[green]Imported '{_esc(p.title)}' (ID: {_esc(p.id)})[/]")


def cmd_import_markdown_many(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    try:
        ps = lib.import_markdown_many([Path(p) for p in args.files], args.category)
    except Exception as exc:
        console.print(f"[red]Batch import error (nothing silently partial):[/] {_esc(str(exc))}")
        sys.exit(1)
    console.print(f"[green]Imported {len(ps)} markdown prompt(s)[/]")


def cmd_backup(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    try:
        b = lib.backup_library(label=getattr(args, "label", None))
    except Exception as exc:
        console.print(f"[red]Backup error:[/] {_esc(str(exc))}")
        sys.exit(1)
    console.print(f"[green]Backup created: {_esc(str(b))}[/]")


def cmd_restore(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    try:
        target = lib.restore_library(Path(args.backup), restore_into=Path(args.into) if args.into else None)
    except Exception as exc:
        console.print(f"[red]Restore error:[/] {_esc(str(exc))}")
        sys.exit(1)
    console.print(f"[green]Restored backup into: {_esc(str(target))}[/]")


def cmd_validate(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    lib.reload()
    errors = lib.get_load_errors()
    if errors:
        for e in errors:
            console.print(f"[red]{_esc(str(e))}[/]")
        sys.exit(1)
    console.print(f"[green]Library valid; {len(lib.all_prompts)} prompt(s), no load errors.[/]")


def cmd_lang(args: argparse.Namespace) -> None:
    requested = getattr(args, "set", None)
    if requested:
        effective = i18n.set_language(requested)
        console.print(f"[green]Language set to '{_esc(str(effective))}'.[/]")
    else:
        console.print(f"[bold]{i18n.t('lang.current')}:[/] {i18n.get_language()}")


def cmd_stats(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    s = lib.stats()
    table = Table(title="PromptForge Library Stats", box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Metric", style="white")
    table.add_column("Count", justify="right", style="green")
    table.add_row("Prompts", str(s["total_prompts"]))
    table.add_row("Variants", str(s["total_variants"]))
    table.add_row("Categories", str(s["categories"]))
    table.add_row("LLMs", str(s["llms"]))
    table.add_row("Functions", str(s["functions"]))
    console.print(table)


def cmd_generate(args: argparse.Namespace) -> None:
    lib = PromptLibrary()
    cat = args.category
    fn = args.function
    llm = args.llm or "claude"
    level = args.level or "staff"

    console.print(
        Panel.fit(
            f"[bold cyan]Generating Prompt[/]  [dim]({_esc(str(level))} / {_esc(str(cat or 'auto'))} / {_esc(str(fn or 'auto'))} / {_esc(str(llm))})[/]",
            border_style="cyan",
        )
    )
    console.print(f"\n[bold]Description:[/]\n{_esc(args.description)}\n")

    try:
        result = generate(
            args.description,
            level=level,
            category=cat,
            function=fn,
            llm=llm,
        )
        console.print(Panel(
            Syntax(result.prompt, "markdown", theme="monokai", word_wrap=True),
            title=f"[bold cyan]{_esc(result.title)}[/]  [dim](ID: {_esc(result.id)})[/]",
            border_style="cyan",
        ))

        if args.save:
            path = result.save_to_library(lib.library_dir)
            console.print(f"[green]Saved to library:[/] {_esc(str(path))}")
        else:
            console.print(
                "\n[dim]Tip: use [bold]--save[/] to save this prompt to the library.[/]"
            )
    except Exception as e:
        console.print(f"[red]Error:[/] {_esc(str(e))}")
        sys.exit(1)


def cmd_interactive(args: argparse.Namespace) -> None:
    """Legacy interactive mode."""
    library = PromptLibrary()
    s = library.stats()
    console.print(
        Panel.fit(
            f"[bold cyan]PromptForge[/]  [dim]{s['total_prompts']} prompts - "
            f"{s['categories']} categories - {s['llms']} LLMs[/]",
            border_style="cyan",
        )
    )

    def pick(options: list[Any], prompt: str, allow_back: bool = False) -> Any:
        if not options:
            console.print("  [dim](nothing here)[/]")
            return None
        table = Table(box=box.SIMPLE, show_header=False)
        table.add_column("#", style="dim", justify="right")
        table.add_column("Name")
        if allow_back:
            table.add_row("0", "← Back")
        for i, opt in enumerate(options, 1):
            label = opt if isinstance(opt, str) else (opt[1] if len(opt) >= 2 else str(opt))
            table.add_row(str(i), _esc(str(label)))
        console.print(table)
        while True:
            choice = RichPrompt.ask(prompt, default="")
            if allow_back and choice == "0":
                return None
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(options):
                    return options[idx]
            except (ValueError, TypeError):
                pass
            console.print("[red]Invalid choice.[/]")

    while True:
        all_llms = library.llms
        llm_options = ["All LLMs"] + [llm.capitalize() for llm in all_llms]
        console.print("\n[bold]Select LLM filter:[/]")
        llm_choice = pick(list(enumerate(llm_options, -1)), "LLM", allow_back=False)
        if llm_choice is None:
            break
        selected_llm_idx = llm_choice[0]
        selected_llm = all_llms[selected_llm_idx] if selected_llm_idx >= 0 else None

        fns = library.functions
        fn_options = ["All Functions"] + [f.capitalize() for f in fns]
        console.print("\n[bold]Select function filter:[/]")
        fn_choice = pick(list(enumerate(fn_options, -1)), "Function", allow_back=False)
        if fn_choice is None:
            break
        selected_fn = fns[fn_choice[0]] if fn_choice[0] >= 0 else None

        cats = library.categories
        console.print("\n[bold]Select category:[/]")
        cat = pick(cats, "Category", allow_back=True)
        if cat is None:
            continue
        cat_id = cat.id

        prompts = library.filter(category=cat_id, llm=selected_llm, function=selected_fn)
        if not prompts:
            console.print("\n  [yellow]No prompts match those filters.[/]")
            continue
        console.print(f"\n  [bold]{len(prompts)}[/] prompts available")
        prompt = pick([(p, p.title) for p in prompts], "Prompt", allow_back=True)
        if prompt is None:
            continue
        p = prompt[0]

        llm_key = selected_llm or None
        variant = p.best_variant(llm_key)
        if not variant:
            continue
        vars_needed = p.detect_variables(llm_key)
        values = {}
        if vars_needed:
            console.print(f"\n[bold]Variables:[/] {_esc(', '.join(vars_needed))}")
            for var in vars_needed:
                val = RichPrompt.ask(f"  {var.replace('_', ' ').lower()}", default="")
                if val:
                    values[var] = val

        text = variant.prompt
        for key, val in values.items():
            text = text.replace(f"{{{{{key}}}}}", val)

        console.print(Panel(
            Syntax(text, "markdown", theme="monokai", word_wrap=True),
            title=f"[bold cyan]{_esc(p.title)}[/] ([white]{_esc(variant.llm)}[/])",
            border_style="cyan",
        ))
        if p.expected_result:
            result = p.expected_result
            for key, val in values.items():
                result = result.replace(f"{{{{{key}}}}}", val)
            console.print(f"\n[bold yellow]Expected result:[/]\n{_esc(result)}\n")

        again = RichPrompt.ask("\n[Enter] continue, [q] quit", default="")
        if again == "q":
            break


def _configure_stdio_utf8() -> None:
    """Best-effort UTF-8 stdio for Windows redirection/PyInstaller (cp1252/cp1256)."""
    changed = False
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is None:
            continue
        enc = (getattr(stream, "encoding", "") or "").lower().replace("_", "-")
        if enc in {"utf-8", "utf8"}:
            continue
        # Prefer reconfigure (works for normal Python streams).
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigured = False
            try:
                reconfigure(encoding="utf-8", errors="replace")
                reconfigured = True
            except (AttributeError, OSError, ValueError, io.UnsupportedOperation):
                reconfigured = False
            if reconfigured:
                changed = True
                continue
        # Fallback for frozen/odd streams: wrap underlying buffer.
        buffer = getattr(stream, "buffer", None)
        if buffer is not None:
            try:
                wrapped = io.TextIOWrapper(buffer, encoding="utf-8", errors="replace", line_buffering=True)
            except (AttributeError, OSError, ValueError, TypeError):
                wrapped = None
            if wrapped is not None:
                setattr(sys, stream_name, wrapped)
                changed = True
    if changed:
        global console
        console = Console()


def main() -> None:
    _configure_stdio_utf8()
    parser = argparse.ArgumentParser(
        prog="promptforge",
        description="Professional Prompt Engineering Toolkit",
    )
    parser.add_argument("--version", action="store_true", help="Show version")

    sub = parser.add_subparsers(dest="command", help="Command")

    p_list = sub.add_parser("list", help="List all prompts")
    p_list.add_argument("--category", "-c", help="Filter by category ID or exact name")
    p_list.add_argument("--function", "-f", help="Filter by function")
    p_list.add_argument("--llm", "-l", help="Filter by LLM")

    p_show = sub.add_parser("show", help="Show prompt details")
    p_show.add_argument("id", nargs="?", help="Prompt ID to show")
    p_show.add_argument("--category", "-c", help="Filter by category")
    p_show.add_argument("--llm", "-l", help="Filter by LLM")

    p_search = sub.add_parser("search", help="Search prompts")
    p_search.add_argument("query", help="Search query")

    p_export = sub.add_parser("export", help="Export prompts to files")
    p_export.add_argument("output", help="Output directory")
    p_export.add_argument("--category", "-c", help="Filter by category ID or exact name")
    p_export.add_argument("--function", help="Filter by function")
    p_export.add_argument("--llm", "-l", help="Filter by LLM")
    p_export.add_argument("--search", "-s", help="Search query filter")
    p_export.add_argument("--format", choices=["md", "txt"], default="md", help="Output format")
    p_export.add_argument("--overwrite", action="store_true", help="Explicitly allow overwriting existing export files")

    p_import = sub.add_parser("import", help="Import a markdown prompt file")
    p_import.add_argument("file", help="Markdown file path")
    p_import.add_argument("--category", "-c", help="Category (inferred from parent dir if omitted)")

    p_import_md = sub.add_parser("import-markdown", help="Import a markdown prompt file safely")
    p_import_md.add_argument("file", help="Markdown file path")
    p_import_md.add_argument("--category", "-c", help="Category (inferred from parent dir if omitted)")

    p_import_many = sub.add_parser("import-markdown-many", help="Atomic-ish multi-file markdown import")
    p_import_many.add_argument("files", nargs="+", help="Markdown files")
    p_import_many.add_argument("--category", "-c", help="Category")

    p_json_export = sub.add_parser("json-export", help="Native versioned JSON export")
    p_json_export.add_argument("output", help="Output directory")
    p_json_export.add_argument("--file", help="Single-file bundle target")
    p_json_export.add_argument("--overwrite", action="store_true", help="Explicit overwrite")

    p_json_import = sub.add_parser("json-import", help="Native JSON import")
    p_json_import.add_argument("file", help="Native JSON file")

    p_backup = sub.add_parser("backup", help="Create restorable library backup")
    p_backup.add_argument("--label", help="Backup label")

    p_restore = sub.add_parser("restore", help="Restore backup into separate target")
    p_restore.add_argument("backup", help="Backup dir")
    p_restore.add_argument("--into", help="Restore target (must not exist)")

    sub.add_parser("validate", help="Validate library; no silent corrupted prompts")

    sub.add_parser("stats", help="Show library statistics")

    p_lang = sub.add_parser("lang", help="Show or set the UI language (fr|en)")
    p_lang.add_argument("set", nargs="?", choices=list(i18n.SUPPORTED_LANGUAGES),
                        help="Language to set (fr or en); omit to show the current one")

    p_generate = sub.add_parser("generate", help="Generate a prompt from description")
    p_generate.add_argument("description", help="Natural language description of what the prompt should do")
    p_generate.add_argument("--level", "-l", choices=list(LEVELS.keys()), default="staff",
                            help="Prompt complexity level (default: staff)")
    p_generate.add_argument("--category", "-c", help="Category (auto-detected if omitted)")
    p_generate.add_argument("--function", "-f", help="Function (auto-detected if omitted)")
    p_generate.add_argument("--llm", choices=LLM_CHOICES, default="claude", help="Target LLM")
    p_generate.add_argument("--save", action="store_true", help="Save to library after generation")

    p_interactive = sub.add_parser("interactive", help="Interactive menu mode")
    p_interactive.add_argument("--category", "-c")
    p_interactive.add_argument("--llm", "-l")

    args = parser.parse_args()

    if args.version:
        console.print(f"[bold cyan]PromptForge[/] v{__version__}")
        return

    if not args.command:
        parser.print_help()
        return

    dispatch = {
        "list": cmd_list,
        "show": cmd_show,
        "search": cmd_search,
        "export": cmd_export,
        "import": cmd_import,
        "import-markdown": cmd_import_markdown,
        "import-markdown-many": cmd_import_markdown_many,
        "json-export": cmd_json_export,
        "json-import": cmd_json_import,
        "backup": cmd_backup,
        "restore": cmd_restore,
        "validate": cmd_validate,
        "stats": cmd_stats,
        "lang": cmd_lang,
        "generate": cmd_generate,
        "interactive": cmd_interactive,
    }
    try:
        dispatch[args.command](args)
    except BrokenPipeError:
        # Downstream pipe closed early (e.g. `promptforge list | head`).
        # Exit quietly without traceback.
        _silence_broken_pipe()
        raise SystemExit(1) from None
    except OSError as e:
        # Windows may raise OSError(errno=22) on broken pipe.
        if getattr(e, "errno", None) in (22, 32):
            _silence_broken_pipe()
            raise SystemExit(1) from None
        raise


if __name__ == "__main__":
    main()
