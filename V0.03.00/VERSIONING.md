# PromptForge V0.03.00 — Convention de version (référence)

> **Règle** : distinguer clairement **version installable**, **stream de développement**, **future version**, **label d'artefact**, **dossier**, **doc**. **Aucune** modif `pyproject`/`__init__`/tags/anciens artefacts pour cette clarification. **Aucun bump** sans autorisation Lot 4.

## 1. Version actuellement installable

- **`0.2.1`**.
- `pyproject.toml` `version`, `promptforge.__version__`, `PromptForge.iss` `AppVersion`, CLI `promptforge --version` → `PromptForge v0.2.1`, installateur `AppVersion`.
- **Ne pas** afficher `0.3.0` comme installé.

## 2. Stream de développement

- **`v0.3.0-dev`** : nom du chantier, rapports, titres, `Package version: 0.2.1 (intentional; not bumped)`.
- **Dossier `V0.03.00/`** : répertoire du stream ; **pas** une version installable.
- `main` reste `v0.2.1` ; tag `v0.2.1` intact.

## 3. Future version

- **`0.3.0`** : prévu au **Lot 4** ; **pas** encore déclaré ; nécessite qualification + **autorisation explicite** + bump autorisé. En attendant, tout affiche `0.2.1`.

## 4. Label d'artefact (≠ version)

- Installateur historique `PromptForge-Setup-0.2.1.exe` ; reconstruit `PromptForge-Setup-0.2.1-postfix.exe`. `-postfix` = reconstruction post-correctifs, **pas** version commerciale.
- `0.3.0-dev` ≠ `0.3.0` ≠ `0.2.1`.

## 5. Lots

- Lot 1 qualification physique · Lot 2 installateur · Lot 3 distribution · Lot 4 release. Orthogonal à la version.

**Installé : `0.2.1`. Stream : `v0.3.0-dev`. Futur : `0.3.0` (Lot 4, autorisation).**
