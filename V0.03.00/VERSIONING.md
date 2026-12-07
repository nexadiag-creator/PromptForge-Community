# PromptForge V0.03.00 — Convention de version (référence)

> **Règle** : distinguer clairement **version installable**, **stream de développement**, **future version**, **label d'artefact**, **dossier**, **doc**. **Aucune** modif `pyproject`/`__init__`/tags/anciens artefacts pour cette clarification. **Aucun bump** sans autorisation Lot 4.

## 1. Version actuellement installable

- **`0.2.1`** (released, unchanged).
- Candidate local V0.03.00: `pyproject.toml` `version`, `promptforge.__version__`, `PromptForge.iss` `AppVersion` default, CLI `promptforge --version` -> `PromptForge v0.3.0rc1`. Released public remains `v0.2.1`.
- **Ne pas** afficher `0.3.0` comme installé.

## 2. Stream de développement

- **`v0.3.0-dev`** : nom du chantier historique. Candidate qualification: **`0.3.0rc1`** (metadata bumped for candidate build; not published).
- **Dossier `V0.03.00/`** : répertoire du stream ; **pas** une version installable.
- `main` reste `v0.2.1` ; tag `v0.2.1` intact. No tag/release created for rc1 without explicit approval.

## 3. Future version

- **`0.3.0rc1`** : candidate prepared locally (not published). **`0.3.0` stable** requires full qualification + explicit authorization.

## 4. Label d'artefact (≠ version)

- Installateur historique `PromptForge-Setup-0.2.1.exe` ; reconstruit `PromptForge-Setup-0.2.1-postfix.exe`. `-postfix` = reconstruction post-correctifs, **pas** version commerciale. Candidate installer default is 0.3.0rc1 but native installer is NOT QUALIFIED.
- `0.3.0-dev` != `0.3.0rc1` != `0.3.0` != `0.2.1`.

## 5. Lots

- Lot 1 qualification physique · Lot 2 installateur · Lot 3 distribution · Lot 4 release. Orthogonal à la version.

**Public released : `0.2.1`. Candidate prepared : `0.3.0rc1` (not published). Stable future : `0.3.0` (explicit authorization).**
