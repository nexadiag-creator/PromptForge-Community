# Contributing to PromptForge

Thank you for your interest in contributing.

## Scope

PromptForge Community is a free, local-first workspace for structuring, organizing, versioning and reusing prompts. Contributions should preserve:
- the code-only packaging model (no private prompt content in distributions),
- the separation between code and user library data,
- keeping user prompt libraries separate from the public code repository; do not add private prompt content or user data.

## Development setup

From the repository root:

```bash
cd V0.03.00
python -m pip install -e ".[dev]"
```

For GUI development, install the optional GUI extra as well:

```bash
python -m pip install -e ".[gui]"
```

## Running tests

```bash
cd V0.03.00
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

By contributing, you agree that your contributions will be licensed under the MIT License (see `LICENSE` at the repository root; versioned copies also exist under `V0.02.00/` and `V0.03.00/`).