# Changelog

## 0.2.1 - prelaunch candidate

This entry describes the candidate prepared on `release/v0.2.1-prelaunch`. The
release, tag and public artifacts are **not** published by this preparation.

### Functional corrections inherited from the qualification branch

- CLI `list`, `export` and GUI filters honour `--function` / function selection.
- Generated prompts no longer overwrite existing prompts when deterministic IDs collide.
- Empty generator descriptions are rejected.
- Selected category and function are included in generated prompt instructions.
- Favorites-first GUI ordering resolves the displayed row consistently.
- Prompt persistence and path handling are hardened.

### Documentation and metadata

- One consistent description: a free, local-first, code-only prompt engineering tool.
- LLM names are described as built-in labels, not provider integrations or qualifications.
- Explicit statement that no LLM provider is called, no key is required and generated text is provider-neutral.
- Platform claims narrowed: Windows wheel/GUI smoke, Linux CI and Qt offscreen, macOS not qualified.
- All documented CLI commands and links reviewed; import, export and GUI editing notes corrected.
- Repository root `LICENSE` added, identical to `V0.02.00/LICENSE`.
- Project URL metadata added to `pyproject.toml`; no documentation site was invented.

### Packaging and CI

- Version bumped from 0.2.0 to 0.2.1 in package metadata and user-facing documentation.
- Build floor raised to `setuptools>=77.0.3` for valid `project.license` metadata.
- CI actions upgraded to `actions/checkout@v7` and `actions/setup-python@v7` (Node 24).
- Dependency audit explicitly limited to audited dependencies; the local package is not on PyPI.
- Added install check, artifact integrity and clean-venv wheel smoke steps to CI.

### Release safety

- Historical `v0.2.0` release, tag and assets are unchanged.
- No prompt library, user data, private report, manifest, secret or API key is included.
- The Community library starts empty; screenshots are illustrative user-created demo data.
