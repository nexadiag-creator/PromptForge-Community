"""Reproducible search benchmark (synthetic data only)."""
from __future__ import annotations

import argparse
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from promptforge.core.library import PromptLibrary
from promptforge.core.models import LLMVariant, Prompt


def make_prompt(i: int) -> Prompt:
    return Prompt(
        id=f"p{i:05d}",
        title=f"Prompt title {i} optimisation sécurité",
        category="dev" if i % 2 == 0 else "ops",
        function="audit" if i % 3 == 0 else "review",
        description=f"Description {i} pour analyse de code et données",
        context="Contexte projet",
        tags=["python", "audit"] if i % 2 == 0 else ["ops", "docker"],
        variants={
            "claude": LLMVariant(llm="claude", prompt=f"Analyse {{code}} numéro {i} " + ("x" * 200)),
            "gpt": LLMVariant(llm="gpt", prompt=f"Review {{code}} numéro {i} " + ("y" * 200)),
            "gemini": LLMVariant(llm="gemini", prompt=f"Check {{code}} numéro {i} " + ("z" * 200)),
        },
    )


def run(n: int, rounds: int, *, mode: str = "disk") -> dict:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        lib = PromptLibrary(library_dir=root / 'lib', user_library_dir=root / 'lib')
        if mode == "disk":
            for i in range(n):
                lib.save_prompt(make_prompt(i))
            lib.reload()
        else:
            # in-memory: isolates filter() cost (no disk I/O in measured path)
            lib._prompts = [make_prompt(i) for i in range(n)]
            lib._by_id = {p.id: p for p in lib._prompts}
        queries = ["audit", "sécurité", "code", "inexistant", "optimisation"]
        samples = []
        # warmup (cache/haystack build) - excluded from timed samples
        for q in queries:
            lib.filter(search=q)
        for _ in range(rounds):
            t0 = time.perf_counter()
            for q in queries:
                lib.filter(search=q)
            samples.append((time.perf_counter() - t0) / len(queries))
        return {
            "n": n,
            "rounds": rounds,
            "mode": mode,
            "avg_ms_per_query": statistics.mean(samples) * 1000,
            "median_ms_per_query": statistics.median(samples) * 1000,
            "p95_ms_per_query": statistics.quantiles(samples, n=20)[18] * 1000 if len(samples) >= 20 else max(samples) * 1000,
            "min_ms": min(samples) * 1000,
            "max_ms": max(samples) * 1000,
        }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="100,1000,10000")
    ap.add_argument("--rounds", type=int, default=30)
    ap.add_argument("--mode", choices=["disk", "memory"], default="memory")
    args = ap.parse_args()
    for size in [int(x) for x in args.sizes.split(",") if x.strip()]:
        r = run(size, args.rounds, mode=args.mode)
        print(f"n={r['n']:>5} mode={r['mode']} avg={r['avg_ms_per_query']:.2f}ms median={r['median_ms_per_query']:.2f}ms p95={r['p95_ms_per_query']:.2f}ms min={r['min_ms']:.2f}ms max={r['max_ms']:.2f}ms")


if __name__ == "__main__":
    main()
