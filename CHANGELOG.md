# Changelog

## 0.3.1 - pre-release (not marked latest)

Pre-release line documented on the default branch. Not marked as latest GitHub release.
See [V0.03.00/CHANGELOG.md](V0.03.00/CHANGELOG.md) for the detailed 0.3.1 change notes.

## 0.2.1 - published release

PromptForge Community v0.2.1 is published as a GitHub release. Its wheel and
source distribution were built from the clean Git archive of tag `v0.2.1`,
pointing to commit `cabc743b7189712eb9db815499249c14f2096187`.

This entry documents the contents and changes of that published release. It
does not describe later documentation or hardening changes on the default
branch.

### Functional corrections

- CLI `list`, `export` and GUI filters honour `--function` / function selection.
- Generated prompts no longer overwrite existing prompts when deterministic IDs collide.
- Empty generator descriptions are rejected.
- Selected category and function are included in generated prompt instructions.
- Favorites-first GUI ordering resolves the displayed row consistently.
- Prompt persistence and path handling are hardened.

### Documentation and metadata

- Product positioning describes a free, local-first, code-only prompt workspace.
- LLM names are built-in labels, not provider integrations or qualifications.
- No LLM provider is called, no API key is required and generated text is provider-neutral.
- Platform claims are limited to the demonstrated checks: Windows wheel installation
  and offscreen GUI smoke, Linux CI and Qt offscreen; macOS is not qualified.
- CLI commands and links were reviewed; import, export and GUI editing notes corrected.
- Repository root `LICENSE` added, identical to `V0.02.00/LICENSE`.
- Project URL metadata added to `pyproject.toml`; no documentation site was invented.

### Packaging and CI

- Package version updated from 0.2.0 to 0.2.1 in metadata and user-facing documentation.
- Build floor raised to `setuptools>=77.0.3` for valid `project.license` metadata.
- CI actions upgraded to `actions/checkout@v7` and `actions/setup-python@v7` (Node 24).
- Dependency audit explicitly limited to audited dependencies; the local package is not on PyPI.
- Install check, artifact integrity and clean-venv wheel smoke steps added to CI.

### Release contents and limitations

- The published v0.2.1 release contains the wheel and source distribution listed on
  the [GitHub release page](https://github.com/nexadiag-creator/PromptForge-Community/releases/tag/v0.2.1).
- No prompt library is bundled; the Community library starts empty.
- Screenshots are illustrative and use user-created demo data.
- The release's Windows GUI qualification is limited to the reported offscreen smoke
  check; physical desktop interaction, Windows 11 and the declared minimum PySide6
  version have not been fully qualified.
- Later hardening and documentation updates on `main` are not retroactively part
  of the immutable v0.2.1 release assets.
