# Third-Party Notices — PromptForge V0.02.00

PromptForge depends on third-party components distributed under their own licenses.

## PySide6 / Qt (runtime dependency)

- Components: PySide6, PySide6_Addons, PySide6_Essentials, PySide6_Pdf, PySide6_WebEngine, shiboken6
- Version observed: 6.12.0
- License: LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
- Source: Qt for Python (PySide6) — https://www.qt.io/qt-for-python
- Obligations: redistribution must comply with LGPL/GPL terms (notices, license text, and mode of distribution as applicable). Review before any binary redistribution.

## Rich (runtime dependency)

- Component: rich
- Version observed: 15.0.0
- License: MIT

## Build / development tools (not shipped in runtime)

- setuptools, wheel, build, pip, pytest, ruff, pip-audit — see their respective upstream licenses.

## Prompt library contents

The 86 prompt JSON files are not part of the MIT-licensed code and are excluded from code-only distributions. Their provenance and redistribution rights are documented in `remediation/AUDIT_PROVENANCE_PROMPTS.md` and `remediation/m5_provenance/`. They are not redistributed.