# PROMPTFORGE V0.3.0 — FINALIZATION AUDIT / LOT 2 — INSTALLATEUR & ALTERNATIVES

> **Note de traçabilité (2026-12-05)** : les compteurs de ce rapport (164 / 209 / 107) reflètent des états **antérieurs** et sont **conservés tels quels** (non réécrits). État final consolidé : **230 tests / 72,84 %** — voir `PROMPTFORGE_V030_CONSOLIDATION_REPORT.md`.

> **Date** : 2026-12-04
> **Périmètre** : v0.3.0-dev (`V0.03.00/`). Aucune modification de version, aucun push/merge/release/publication.
> **Objectif de la mission** : finalisation du produit vers une véritable distribution utilisable par les utilisateurs finaux.

---

## 1. Constat préliminaire

PromptForge v0.3.0-dev est, au 2026-12-04, dans un état de **maturité technique avancée** :

- Cœur de données-intégrité validé et testé (164 tests complets, 4 skips ; suite ciblée 107 passed / 1 skipped).
- Packaging Python validé (wheel + sdist, `twine check`, clean-venv smoke, CLI OK).
- Anti-perte silencieuse confirmée sur tous les chemins (GUI/CLI/core/generator/editor).
- Correctifs FR / oversized / round-trip implémentés et testés.

- **Écart restant majeur** : **aucun installateur natif Windows n’existe**, alors que le lot 2 de la finalisation vise l’étude/stratégie d’installation (et, plus largement, la distribution finale).

---

## 2. État réel du dépôt (preuves)

| Élément | Valeur | Preuve |
|---|---|---|
| Branche | `fix/import-markdown-collision-protection` | CONFIRMÉ |
| HEAD | `ddeee7f1e0502d74fc5fbc2841f003e11cffb18` | CONFIRMÉ |
| `main` / `origin/main` | `b0c2091f3bf70a512ce790c1a515464d6ef57f5d` | CONFIRMÉ |
| Tag `v0.2.1` | `bc3ce8a75a75384fab90d074d6c63ddedbc53227` | CONFIRMÉ |
| Version metadata | `0.2.1` (pyproject, `__init__`, wheel) | CONFIRMÉ |
| Tests complets | 209 passed / 4 skipped (PySide6 6.12.1) ; 209 passed / 4 skipped (6.6.0) | CONFIRMÉ |
| Suite ciblée finale | 107 passed / 1 skipped | CONFIRMÉ |
| Ruff / compileall / build / twine / smoke / pip-audit | OK | CONFIRMÉ |
| Working tree | `M PROMPTFORGE_WINGET_DISTRIBUTION_PLAN.md` + non-suivis `V0.03.00/`, `archive/` | CONFIRMÉ |

**Aucune installation physique** n’a été réalisée (lot 1, bloqué matériel).

---

## 3. État des preuves existantes (réutilisables pour l’installateur)

- **CLI installable** : wheel code-only + `rich>=13`; entry point `promptforge`; clean-venv smoke OK.
- **GUI** : lazy loader (`promptforge.gui:main`) avec remediation + exit 2 si PySide6 absent ; dépendance optionnelle `gui = ["PySide6>=6.6"]`.
- **Données utilisateur** : `PROMPTFORGE_DATA_DIR` (défaut `%APPDATA%/PromptForge` sur Windows) ; `<data>/library`, `<data>/favorites.json`, `<data>/geometry.json`, `<data>/backups`.
- **Packaging** : setuptools, src-layout, code-only (`exclude-package-data` prompts/categories/geometry/favorites), `include-package-data = false`.
- **Anti-perte** : backup/restore/SHA/favorites — implémentés et testés.

---

## 4. Analyse comparative des solutions d’installation (Lot 2)

### 4.1 Contexte architecture (constats de l’audit)

- Application Python 3.11+ (classifiers 3.11/3.12), runtime deps : `rich>=13` (CLI) ; optionnelle `PySide6>=6.6` (GUI).
- Distribution code-only : les prompts sont gérés par l’utilisateur (jamais embarqués).
- Données persistantes : répertoire utilisateur Windows (`%APPDATA%/PromptForge`) avec `library/`, `favorites.json`, `geometry.json`, `backups/`.
- GUI lazy : n’importe pas Qt si optionnel absent ; remediation + exit 2.

### 4.2 Options évaluées

| # | Option | Type | Avantages | Inconvénients | Coûts | Pertinence PromptForge |
|---|---|---|---|---|---|---|
| 1 | **Pip + wheel existant** (statu quo) | Logiciel | Déjà validé (CLI, clean venv); zéro friction build | Non natif ; pas de lifecycle installateur ; GUI exige `--extra gui` ; non WinGet | Faible | Faible pour distribution finale |
| 2 | **Inno Setup natif** | Installateur EXE/MSI | UX Windows native ; désinstall propre ; potentiel WinGet (MSI); lifecycle custom | Build = Windows ; bundling Python embeddable + rich + PySide6 + Qt plugins complexe ; SmartScreen/signing ; rollback custom | Élevé (dev + build env) | **Élevée (cible roadmap)** |
| 3 | **PyInstaller** (onefile / one-dir) | Installateur EXE | EXE unique ; bundling auto ; distribution simple | Bundling Qt/PySide6 complexe ; taille ; testing ; pas « Inno » mais natif EXE | Moyen-élevé | Moyenne (transitoire) |
| 4 | **Portable** (launcher + portable Python) | Logiciel | Simple | UX faible ; pas natif ; lifecycle faible | Faible | Faible |
| 5 | **MSIX / WiX** | Installateur natif | Windows-native ; WinGet MSI/MSIX ; rollback MSI | Courbe d’app. ; cert ; complexité | Élevé | Faible-moyenne (hors cible historique) |

### 4.3 Analyse détaillée par option

1. **Pip + wheel** : confirmé par smoke tests. CLI OK ; GUI bloqué sans extra. Distribution « réelle » mais non installateur natif. Avantage : preuve de concept. Inconvénient : friction utilisateur final, pas de désinstall propre, pas de mise à jour simplifiée, WinGet impossible (documenté).

2. **Inno Setup natif** : le projet a historiquement orienté vers Inno Setup (docs phase 3/5 : « absence d’installateur natif » réservée). Architecture cible : install par utilisateur (per-user) de Python embeddable + `rich` + code + (optionnel) PySide6 ; raccourcis ; données via `%APPDATA%` préservées ; désinstall sans toucher données perso ; signature/SmartScreen ; rollback. Avantages : aligne avec roadmap WinGet + lifecycle ; cohérence anti-perte (backup dir). Inconvénients : complexité build/bundling, env Windows, signing, update strategy.

3. **PyInstaller** : alternative à fort potentiel (EXE unique) ; nécessite validation bundler Qt/PySide6; taille; testing physique. Moins aligné avec l’historique « Inno Setup ».

4. **Portable** : insuffisant pour objectif « utilisateur final » (UX, lifecycle).

5. **MSIX/WiX** : pertinente pour WinGet MSI, mais courbe d’apprentissage et hors périmètre immédiat.

### 4.4 Recommandation (Lot 2)

- **Recommandation : Inno Setup natif (EXE/MSI) comme architecture de distribution principale**, avec :
  - cible : install **per-user** (principale) ; éventail système si politique entreprise.
  - composants : Python embeddable + runtime `rich` + code PromptForge + option GUI `PySide6>=6.6`.
  - données utilisateur : `%APPDATA%/PromptForge` (via `PROMPTFORGE_DATA_DIR`), préservées (désinstall ≠ purge données perso).
  - raccourcis CLI/GUI.
  - signature numérique (requis pour distribution largement automatisable ; sinon signature explicite documentée).
  - rollback : conservation de version précédente + sauvegardes.
- **Alternative transitoire** : PyInstaller onefile comme distribuable natif rapide (si temps court), mais recommandé de préférence Inno pour cible WinGet.

---

## 5. Risques et réserves

- **Risque bundling Qt/PySide6** via Inno (plugins, platform dirs) — à valider avant qualification.
- **SmartScreen/signature** — non résolu (décision release).
- **PySide6>=6.6 min** — validé offscreen, pas physiquement GUI.
- **Données utilisateur** — préservation désinstall.
- **Lifecycle/update** — à couvrir lot 1/4.

## 6. Plan d’exécution des lots 1 à 4

1. Lot 1 : qualification physique (préparée, bloquée HW).
2. Lot 2 : installer natif — **étude faite (ce rapport) ; recommandation Inno Setup ; préparation script/spec isolée si feu vert**.
3. Lot 3 : distribution réelle après installateur validé.
4. Lot 4 : release 0.3.0 (bump, tests, PR, publication — autorisation requise).

## 7. Conditions de release

- Physical qualification terminée (lot 1).
- Installateur natif construit + qualifié (lot 2).
- Distribution vérifiée (lot 3).
- Documentation finale.
- Vérifs artefacts.
- Bump 0.3.0 — **autorisation explicite requise**.
- Tests finaux, PR/review, publication — **autorisation explicite requise**.

## 8. Conclusion

PromptForge v0.3.0-dev est techniquement abouti côté cœur applicatif et packaging logiciel. La finalisation vers une **véritable distribution utilisable** est maintenant bien positionnée : l’état réel du dépôt, les preuves et l’analyse comparative convergent vers une recommandation d’**installateur natif (Inno Setup)** comme brique de distribution finale, conditionnée à la qualification physique et à la prise de décision humaine.
