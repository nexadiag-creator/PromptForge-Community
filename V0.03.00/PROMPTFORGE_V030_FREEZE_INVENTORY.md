# PromptForge V0.03.00 — Inventaire de gel (Git)

> **Date** : 2026-12-05
> **Objet** : inventaire **précis** des fichiers à inclure dans un éventuel commit de gel de `V0.03.00/`.
> **Avertissement** : `V0.03.00/` est **entièrement non suivi** dans le dépôt parent `E:\Projects\21_11-DEV_Concurrentiel (PromptForge)`. **Ne pas** faire `git add .` dans le dépôt parent (il contient d'autres éléments préexistants). **Ne rien committer sans validation humaine de cet inventaire.**

## 1. Règles de sécurité du gel

- **Cible** : ajouter **uniquement** le répertoire `V0.03.00/` (chemins explicites), jamais `.` à la racine du dépôt parent.
- **Exclure** : caches et artefacts. `.gitignore` couvre déjà `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.ruff_cache/`, `.coverage`.
- **⚠️ `.mypy_cache/` n'est PAS ignoré** par `.gitignore` actuel → à exclure explicitement (ou l'ajouter au `.gitignore` avant tout `add`).
- **Version** : `0.2.1` partout ; **aucun** bump.
- **Aucun** push / merge / PR / tag / release / publication.

## 2. Commande de gel proposée (à valider, non exécutée)

```powershell
# Depuis le dépôt parent, chemins EXPLICITES uniquement :
git -C "E:\Projects\21_11-DEV_Concurrentiel (PromptForge)" add -- `
  "V0.03.00/.gitignore" `
  "V0.03.00/pyproject.toml" "V0.03.00/README.md" "V0.03.00/CHANGELOG.md" `
  "V0.03.00/LICENSE" "V0.03.00/MANIFEST.in" "V0.03.00/VERSIONING.md" `
  "V0.03.00/ARCHITECTURE_DATA_INTEGRITY.md" "V0.03.00/NATIVE_JSON_SCHEMA.md" "V0.03.00/GUI_CLI_MATRIX.md" `
  "V0.03.00/THIRD_PARTY_NOTICES.md" `
  "V0.03.00/.github" "V0.03.00/docs" "V0.03.00/installer" "V0.03.00/winget" `
  "V0.03.00/src" "V0.03.00/tests" `
  "V0.03.00/PROMPTFORGE_V030_*.md"
# Puis vérifier avant commit :
git -C "E:\Projects\21_11-DEV_Concurrentiel (PromptForge)" status --short -- V0.03.00
```

> La validation `git status` doit montrer **uniquement** des fichiers listés ci-dessous (aucun `__pycache__`, `.pyc`, `.mypy_cache`, `.coverage`).

## 3. Inventaire complet (69 fichiers, 491 740 octets, hors caches)

### Racine (12)
```
.gitignore
ARCHITECTURE_DATA_INTEGRITY.md
CHANGELOG.md
GUI_CLI_MATRIX.md
LICENSE
MANIFEST.in
NATIVE_JSON_SCHEMA.md
PROMPTFORGE_V030_CONSOLIDATION_REPORT.md   (nouveau — ce rapport)
PROMPTFORGE_V030_FINALIZATION_AUDIT.md
PROMPTFORGE_V030_FREEZE_INVENTORY.md       (nouveau — ce document)
PROMPTFORGE_V030_IMPLEMENTATION_REPORT.md
PROMPTFORGE_V030_INITIAL_AUDIT.md
PROMPTFORGE_V030_PHYSICAL_CHECKLIST.md     (nouveau — checklist)
PROMPTFORGE_V030_PHYSICAL_QUALIFICATION.md
PROMPTFORGE_V030_QUALIFICATION_REPORT.md
PROMPTFORGE_V030_RELEASE_READINESS.md
pyproject.toml
README.md
THIRD_PARTY_NOTICES.md
VERSIONING.md
```

### `.github/` (1)
```
.github/workflows/ci.yml
```

### `docs/` (5)
```
docs/development.md
docs/generator.md
docs/guide.md
docs/index.md
docs/tutorial.md
```

### `installer/` (5)
```
installer/build.ps1
installer/PromptForge.iss
installer/PROMPTFORGE_V030_INSTALLER_QUALIFICATION.md
installer/PROMPTFORGE_V030_POSTFIX_INSTALLER_QUALIFICATION.md
installer/README.md
```

### `src/promptforge/` (19)
```
src/promptforge/__init__.py
src/promptforge/__main__.py
src/promptforge/_gui_app.py
src/promptforge/cli.py
src/promptforge/design.py
src/promptforge/editor.py
src/promptforge/generator.py
src/promptforge/gui.py
src/promptforge/i18n.py
src/promptforge/theme.py
src/promptforge/assets/library/.gitkeep
src/promptforge/core/__init__.py
src/promptforge/core/integrity.py
src/promptforge/core/library.py
src/promptforge/core/models.py
src/promptforge/core/native_json.py
src/promptforge/core/paths.py
src/promptforge/core/presentation.py
src/promptforge/core/winnames.py
```

### `tests/` (18)
```
tests/conftest.py
tests/test_cli_errors.py
tests/test_cli_filters.py
tests/test_data_integrity_v030.py
tests/test_design.py
tests/test_first_run.py
tests/test_functional_matrix.py
tests/test_generator.py
tests/test_gui_ordering.py
tests/test_i18n.py
tests/test_layered_library.py
tests/test_library.py
tests/test_packaging_leak.py
tests/test_paths.py
tests/test_phase3_hardening.py
tests/test_release_metadata.py
tests/test_security.py
tests/test_source_encoding.py
```

### `winget/` (4)
```
winget/NexaDiag.PromptForgeCommunity.0.2.1.yaml
winget/NexaDiag.PromptForgeCommunity.installer.yaml
winget/NexaDiag.PromptForgeCommunity.locale.en-US.yaml
installer/WINGET.md
```

> Après ajout des 3 nouveaux documents, le total passe de 69 à **72 fichiers**. Les 3 fichiers exclus à ne jamais ajouter : `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `__pycache__/`, `*.pyc`, `.coverage`.