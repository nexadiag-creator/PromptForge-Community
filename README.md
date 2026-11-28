# PromptForge

Professional Prompt Engineering Toolkit — browse, filter, and generate AI prompts organized by **category**, **function**, and **LLM**.

- **86 prompts** across 15 categories
- **Code-only distribution** by default (prompts stay in the source tree / user library)
- **Local-first**, no network service, no telemetry
- **MIT License** (code) — see `V0.02.00/LICENSE`

## Quick start

```bash
cd V0.02.00
pip install -e .
promptforge-gui   # GUI
promptforge       # CLI
```

## Documentation

- `V0.02.00/README.md` — full feature documentation
- `V0.02.00/docs/` — guides, tutorials, development notes
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`

## Tests

```bash
cd V0.02.00
ruff check .
pytest -q
```

## License

Code is licensed under MIT. See `V0.02.00/LICENSE` and `V0.02.00/THIRD_PARTY_NOTICES.md`.  
Prompt library contents are not covered by the code license and are not redistributed in code-only distributions.