#!/usr/bin/env python3
"""Generate a reproducible synthetic PromptForge demo dataset and screenshots.

Safety: uses ONLY synthetic data in an isolated temp directory. Never reads or
writes the user's real PromptForge data.
"""
from __future__ import annotations

import argparse
import os
import shutil
import tempfile
from pathlib import Path


def build_demo_library(data_dir: Path) -> None:
    os.environ["PROMPTFORGE_DATA_DIR"] = str(data_dir)
    os.environ.setdefault("PROMPTFORGE_CONFIG_DIR", str(data_dir.parent / "cfg"))
    os.environ.setdefault("PROMPTFORGE_BACKUP_DIR", str(data_dir.parent / "bak"))
    from promptforge import PromptLibrary
    from promptforge.core.models import LLMVariant, Prompt

    lib = PromptLibrary()
    samples = [
        Prompt(
            id="meeting-summary",
            title="Meeting summary",
            category="productivity",
            function="summarize",
            tags=["meeting", "notes"],
            description="Summarize meeting notes into action items.",
            variables=["notes"],
            expected_result="Clear action list",
            variants={
                "claude": LLMVariant(llm="claude", name="Claude concise", prompt="Summarize these meeting notes into decisions and action items:\n{{notes}}", notes="Demo only", system_prompt="Be concise and factual."),
                "chatgpt": LLMVariant(llm="chatgpt", name="ChatGPT detailed", prompt="Read the notes and produce a structured summary with owners and deadlines:\n{{notes}}", notes="", system_prompt=""),
            },
        ),
        Prompt(
            id="bug-report-triage",
            title="Bug report triage",
            category="dev",
            function="analyze",
            tags=["bug", "qa"],
            description="Turn a bug report into repro steps.",
            variables=["report"],
            expected_result="Repro checklist",
            variants={"claude": LLMVariant(llm="claude", name="", prompt="Given this bug report, extract expected/actual behavior and repro steps:\n{{report}}", notes="Demo only", system_prompt="")},
        ),
        Prompt(
            id="welcome-email",
            title="Welcome email draft",
            category="writing",
            function="draft",
            tags=["email", "onboarding"],
            description="Draft a friendly welcome email.",
            variables=["name"],
            expected_result="Email draft",
            variants={"chatgpt": LLMVariant(llm="chatgpt", name="Friendly", prompt="Write a friendly welcome email for {{name}}.", notes="", system_prompt="")},
        ),
    ]
    for p in samples:
        lib.save_prompt(p)


def capture_screenshots(out_dir: Path) -> list[Path]:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from promptforge import PromptLibrary
    from promptforge._gui_app import PromptForgeGUI
    from promptforge.editor import PromptEditor

    app = QApplication.instance() or QApplication([])
    out_dir.mkdir(parents=True, exist_ok=True)
    shots: list[Path] = []

    win = PromptForgeGUI()
    win.resize(1200, 760)
    win.show()
    app.processEvents()
    shot = out_dir / "01-library.png"
    win.grab().save(str(shot))
    shots.append(shot)

    # select meeting-summary prompt deterministically
    target_row = None
    for i in range(win.prompt_list.count()):
        item = win.prompt_list.item(i)
        pid = item.data(256) if item is not None else None  # Qt.UserRole
        if pid == "meeting-summary":
            target_row = i
            break
    if target_row is None:
        raise RuntimeError("Demo failed: meeting-summary not found in list")
    win.prompt_list.setCurrentRow(target_row)
    app.processEvents()
    if not win.current_prompt or win.current_prompt.id != "meeting-summary":
        # fallback: force selection handler
        win._on_prompt_selected(target_row)
        app.processEvents()
    # Fill variables for deterministic copy verification
    for key, edit in getattr(win, "var_inputs", {}).items():
        if "note" in key.lower():
            edit.setText("Synthetic demo notes: decide owner and deadline.")
        else:
            edit.setText("synthetic-value")
    win._generate()
    app.processEvents()
    shot = out_dir / "02-preview.png"
    win.grab().save(str(shot))
    shots.append(shot)

    # copy prompt (synthetic) and verify clipboard
    win._copy()
    app.processEvents()
    clip = (app.clipboard().text() or "").lower()
    if not clip or ("meeting" not in clip and "résume" not in clip and "resume" not in clip and "notes" not in clip):
        raise RuntimeError(f"Demo copy verification failed: unexpected clipboard content: {clip[:120]!r}")

    win.search_input.setText("bug")
    app.processEvents()
    shot = out_dir / "03-search.png"
    win.grab().save(str(shot))
    shots.append(shot)
    win.search_input.setText("")
    app.processEvents()

    lib = PromptLibrary()
    prompt = lib.get_prompt("meeting-summary")
    dlg = PromptEditor(lib, prompt, win)
    dlg.resize(980, 760)
    dlg.show()
    app.processEvents()
    shot = out_dir / "04-editor.png"
    dlg.grab().save(str(shot))
    shots.append(shot)

    dlg.variant_list.setCurrentRow(0)
    app.processEvents()
    dlg._rename_variant()
    app.processEvents()
    shot = out_dir / "05-rename.png"
    dlg.grab().save(str(shot))
    shots.append(shot)
    dlg.close()

    # export verification (synthetic only)
    export_path = out_dir / "meeting-summary.export.json"
    import json

    from promptforge.core.native_json import prompt_to_native
    p = lib.get_prompt("meeting-summary")
    if p is None:
        raise RuntimeError("Demo export verification failed: missing synthetic prompt")
    export_path.write_text(json.dumps(prompt_to_native(p), ensure_ascii=False, indent=2), encoding="utf-8")
    if not export_path.is_file() or "meeting-summary" not in export_path.read_text(encoding="utf-8"):
        raise RuntimeError("Demo export verification failed: exported file missing")

    win.close()
    return shots


def build_gif(frames: list[Path], out_path: Path, duration_ms: int = 900) -> Path | None:
    try:
        from PIL import Image
    except Exception:
        return None
    images = [Image.open(p).convert("RGB") for p in frames if p.is_file()]
    if not images:
        return None
    out_path.parent.mkdir(parents=True, exist_ok=True)
    images[0].save(out_path, save_all=True, append_images=images[1:], duration=duration_ms, loop=0)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="", help="Output directory for screenshots (default: temp)")
    ap.add_argument("--data-dir", default="", help="Isolated synthetic data dir (default: temp)")
    ap.add_argument("--clean", action="store_true", help="Delete output/data dirs before generating")
    ap.add_argument("--gif", action="store_true", help="Also build demo.gif from captured screenshots (requires Pillow)")
    args = ap.parse_args()

    root = Path(args.data_dir) if args.data_dir else Path(tempfile.mkdtemp(prefix="pf-demo-"))
    data_dir = root / "data"
    out_dir = Path(args.out) if args.out else root / "screenshots"
    if args.clean:
        shutil.rmtree(out_dir, ignore_errors=True)
        shutil.rmtree(data_dir, ignore_errors=True)
    (root / "cfg").mkdir(parents=True, exist_ok=True)
    (root / "bak").mkdir(parents=True, exist_ok=True)
    build_demo_library(data_dir)
    shots = capture_screenshots(out_dir)
    gif = build_gif(shots, out_dir / "demo.gif") if args.gif else None
    print(f"Synthetic demo data: {data_dir}")
    for s in shots:
        print(f"SHOT={s}")
    if gif:
        print(f"GIF={gif}")
    elif args.gif:
        print("GIF=SKIPPED (Pillow not available)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
