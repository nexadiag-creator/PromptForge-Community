# Contributing to PromptForge

Thank you for your interest in contributing.

## Scope

PromptForge Community is a free, local-first workspace for structuring, organizing, versioning and reusing prompts. Contributions should preserve:
- the code-only packaging model (no private prompt content in distributions),
- the separation between code and user library data,
- keeping user prompt libraries separate from the public code repository; do not add private prompt content or user data.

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

On headless Linux, run `QT_QPA_PLATFORM=offscreen pytest -q`.

## Pull requests

- Keep changes minimal and focused.
- Add or update tests when changing behavior.
- Do not commit secrets, local paths, or personal data.
- Do not add prompt libraries, personal data, or local machine paths to the public repository.
- Update documentation when behavior changes.

## License

By contributing, you agree that your contributions will be licensed under the MIT License (see `LICENSE` at the repository root; `V0.02.00/LICENSE` is identical).