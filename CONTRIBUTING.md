# Contributing to PromptForge

Thank you for your interest in contributing.

## Scope

PromptForge is a local-first, free prompt engineering toolkit. Contributions should preserve:
- the code-only packaging model (no private prompt content in distributions),
- the separation between code and user library data,
- the integrity of the 86 prompt files (any change must be justified and compared to SHA-256 baselines).

## Development setup

```bash
cd V0.02.00
pip install -e ".[dev]"
```

## Running tests

```bash
cd V0.02.00
ruff check .
pytest -q
```

## Pull requests

- Keep changes minimal and focused.
- Add or update tests when changing behavior.
- Do not commit secrets, local paths, or personal data.
- Do not modify prompt contents without a documented justification and baseline comparison.
- Update documentation when behavior changes.

## License

By contributing, you agree that your contributions will be licensed under the MIT License (see `V0.02.00/LICENSE`).