#!/usr/bin/env python3
"""PromptForge V0.02.00 — CLI Prompt Engineering Toolkit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt as RichPrompt
from rich.syntax import Syntax
from rich.table import Table

from promptforge import PromptLibrary, __version__
from promptforge.core.models import LLM_CHOICES, Prompt
from promptforge.generator import LEVELS, generate

console = Console()


def _resolve_category_ids(library, value: str | None) -> list[str] | None:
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


def _render_prompt(p: Prompt, llm: str | None = None, show_source: bool = False):
    variant = p.best_variant(llm)
    if not variant:
        return
    title = f"[bold cyan]{p.title}[/]  [dim]({p.category} · {p.function})[/]"
    header = Panel(
        f"[dim]LLM:[/] [white]{variant.llm.capitalize()}[/]  "
        f"[dim]ID:[/] [white]{p.id}[/]"
        + (f"\n[dim]{p.description}[/]" if p.description else ""),
        title=title,
        border_style="cyan",
    )
    console.print(header)
    console.print(Syntax(variant.prompt, "markdown", theme="monokai", word_wrap=True))
    if p.expected_result:
        console.print(f"\n[bold yellow]Expected Result:[/]\n{p.expected_result}")
    if show_source and p.source:
        console.print(f"\n[dim]Source: {p.source}[/]")
    console.print()


def cmd_list(args):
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
    )
    table.add_column("Title", style="white", no_wrap=True)
    table.add_column("Category", style="dim")
    table.add_column("Function", style="dim")
    table.add_column("LLMs", style="blue")
    table.add_column("Variants", justify="right", style="green")

    for cid in cat_ids:
        prompts = lib.filter(category=cid, function=function, llm=llm)
        for p in prompts:
            llm_list = ", ".join(k.capitalize() for k in p.variants)
            table.add_row(
                p.title,
                cid.replace("_", " ").title(),
                p.function.capitalize() if p.function else "—",
                llm_list,
                str(len(p.variants)),
            )

    console.print(table)


def cmd_show(args):
    lib = PromptLibrary()
    if args.id:
        p = lib.get_prompt(args.id)
        if p:
            _render_prompt(p, args.llm, show_source=True)
        else:
            console.print(f"[red]Prompt '{args.id}' not found.[/]")
        return

    prompts = lib.filter(category=args.category, llm=args.llm)

    if not prompts:
        console.print("[yellow]No prompts found.[/]")
        return

    for p in prompts:
        _render_prompt(p, args.llm)


def cmd_search(args):
    lib = PromptLibrary()
    results = lib.filter(search=args.query)
    if not results:
        console.print(f"[yellow]No results for '{args.query}'.[/]")
        return

    console.print(f"[bold]{len(results)}[/] result(s) for [cyan]'{args.query}'[/]\n")
    table = Table(box=box.SIMPLE, header_style="bold")
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Title", style="white")
    table.add_column("Category", style="dim")
    table.add_column("Function", style="dim")
    for p in results:
        table.add_row(p.id, p.title, p.category, p.function)
    console.print(table)


def cmd_export(args):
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
        count = lib.export_prompts(prompts, out, fmt=args.format)
    except Exception as exc:
        console.print(f"[red]Export error:[/] {exc}")
        sys.exit(1)
    console.print(f"[green]Exported {count} file(s) to {out.resolve()}[/]")


def cmd_import(args):
    lib = PromptLibrary()
    path = Path(args.file)
    if not path.is_file():
        console.print(f"[red]File not found: {path}[/]")
        sys.exit(1)

    try:
        p = lib.import_markdown(path, args.category)
    except Exception as exc:
        console.print(f"[red]Import error:[/] {exc}")
        sys.exit(1)
    if p:
        console.print(f"[green]Imported '{p.title}' (ID: {p.id})[/]")
    else:
        console.print("[red]Failed to import file.[/]")
        sys.exit(1)


def cmd_stats(args):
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


def cmd_generate(args):
    lib = PromptLibrary()
    cat = args.category
    fn = args.function
    llm = args.llm or "claude"
    level = args.level or "staff"

    console.print(
        Panel.fit(
            f"[bold cyan]Generating Prompt[/]  [dim]({level} · {cat or 'auto'} · {fn or 'auto'} · {llm})[/]",
            border_style="cyan",
        )
    )
    console.print(f"\n[bold]Description:[/]\n{args.description}\n")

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
            title=f"[bold cyan]{result.title}[/]  [dim](ID: {result.id})[/]",
            border_style="cyan",
        ))

        if args.save:
            path = result.save_to_library(lib.library_dir)
            console.print(f"[green]Saved to library:[/] {path}")
        else:
            console.print(
                "\n[dim]Tip: use [bold]--save[/] to save this prompt to the library.[/]"
            )
    except Exception as e:
        console.print(f"[red]Error:[/] {e}")


def cmd_interactive(args):
    """Legacy interactive mode."""
    library = PromptLibrary()
    s = library.stats()
    console.print(
        Panel.fit(
            f"[bold cyan]PromptForge[/]  [dim]{s['total_prompts']} prompts · "
            f"{s['categories']} categories · {s['llms']} LLMs[/]",
            border_style="cyan",
        )
    )

    def pick(options, prompt, allow_back=False):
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
            table.add_row(str(i), str(label))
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
            console.print(f"\n[bold]Variables:[/] {', '.join(vars_needed)}")
            for var in vars_needed:
                val = RichPrompt.ask(f"  {var.replace('_', ' ').lower()}", default="")
                if val:
                    values[var] = val

        text = variant.prompt
        for key, val in values.items():
            text = text.replace(f"{{{{{key}}}}}", val)

        console.print(Panel(
            Syntax(text, "markdown", theme="monokai", word_wrap=True),
            title=f"[bold cyan]{p.title}[/] ([white]{variant.llm}[/])",
            border_style="cyan",
        ))
        if p.expected_result:
            result = p.expected_result
            for key, val in values.items():
                result = result.replace(f"{{{{{key}}}}}", val)
            console.print(f"\n[bold yellow]Expected result:[/]\n{result}\n")

        again = RichPrompt.ask("\n[Enter] continue, [q] quit", default="")
        if again == "q":
            break


def main():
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

    p_import = sub.add_parser("import", help="Import a markdown prompt file")
    p_import.add_argument("file", help="Markdown file path")
    p_import.add_argument("--category", "-c", help="Category (inferred from parent dir if omitted)")

    sub.add_parser("stats", help="Show library statistics")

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
        "stats": cmd_stats,
        "generate": cmd_generate,
        "interactive": cmd_interactive,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
