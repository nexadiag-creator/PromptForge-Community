# PromptForge v0.3.0-dev — Consolidation Report

> **Date** : 2026-12-05
> **Périmètre** : `V0.03.00/` uniquement. **Aucune** modification de code lors de cette consolidation documentaire. Version `0.2.1` inchangée. **Aucun** bump, **aucun** push/merge/PR/tag/release/publication.
> **Objet** : figer l'état technique consolidé et préserver la traçabilité des rapports historiques (209 tests) sans réécrire leurs résultats.

## 1. État final consolidé (preuves ré-exécutées)

| Indicateur | Valeur | Preuve |
|---|---|---|
| Suite complète | **230 passed, 4 skipped** | `pytest -q` (offscreen) |
| Couverture | **72,84 %** (gate ≥ 70 %) | `pytest --cov=promptforge` |
| Ruff | **0 erreur** | `ruff check .` |
| mypy (configuré, `check_untyped_defs`) | **0 erreur, 18 fichiers** | `mypy src/promptforge` |
| Suites de protection (ré-exécutées séparément) | **103 passed, 1 skipped** | `test_data_integrity_v030`, `test_security`, `test_packaging_leak`, `test_release_metadata`, `test_first_run` |
| Prompts privés packagés | **0** | `assets/library/prompts` → 0 JSON |
| Garde anti-mojibake | **opérationnelle** | détecte `ImportÃ©` ; `_gui_app.py` UTF-8 sans BOM, 0 marqueur |
| Version metadata | **0.2.1** (cohérente) | `pyproject.toml`, `__init__.py`, `PromptForge.iss` |

## 2. Corrections de la passe de consolidation (2026-12-05)

- **Intégrité des textes** : `_gui_app.py` ré-encodé en UTF-8 propre (mojibake UTF-8/CP1252 corrigé) + `tests/test_source_encoding.py` (garde anti-régression).
- **Sécurité des imports** : import Markdown plafonné à 2 MiB (parité JSON), lecture unique, UTF-8 invalide/oversize → `PromptValidationError` explicite.
- **Cohérence FR/EN** : 100 % des chaînes GUI/editor routées via le catalogue i18n (FR/EN) ; onboarding localisé.
- **Design system** : `STYLE` dupliqué supprimé ; `design.base_stylesheet` = source unique ; thème `PROMPTFORGE_THEME` (dark/light) appliqué au stylesheet + QPalette.
- **CI** : job `windows-latest` (ruff, mypy, pytest offscreen, garde encodage, pip check).
- **Docs** : entrée CHANGELOG + correction typographique.

## 3. Rapports historiques dont les compteurs sont antérieurs (conservés)

Ces rapports reflètent un état **antérieur** (209 tests). Leurs chiffres **ne sont pas réécrits** ; une note de traçabilité y a été ajoutée.

| Rapport | Compteur historique |
|---|---|
| `PROMPTFORGE_V030_RELEASE_READINESS.md` | 209 passed / 4 skipped |
| `PROMPTFORGE_V030_QUALIFICATION_REPORT.md` | 209 passed / 4 skipped ; targeted 54 |
| `PROMPTFORGE_V030_IMPLEMENTATION_REPORT.md` | 209 passed / 4 skipped |
| `PROMPTFORGE_V030_FINALIZATION_AUDIT.md` | 164 / 209 / 107 (états antérieurs) |
| `PROMPTFORGE_V030_PHYSICAL_QUALIFICATION.md` | 209 passed / 4 skipped |

## 4. Réserves maintenues (non levées par cette consolidation)

- **GUI hors écran** : lancement clair/sombre vérifié, mais **inspection visuelle humaine non démontrée**.
- **CI Windows** : job **présent** (PASS) ; exécution GitHub Actions à confirmer via journaux ; **required check NON VÉRIFIÉ** (règle de protection dépôt, hors code).
- **Distribution** : aucun hébergement public, **signature non vérifiée** → NO-GO.
- **Physique** : Win10 partiellement qualifié ; **Win11 BLOCKED**, **reboot réel NOT TESTED**, **v1→v2 NOT TESTED**.

## 5. Verdict

- **GO — consolidation technique locale** : preuves solides et ré-exécutées.
- **NO-GO — distribution publique** : inchangé.

## 6. Prochaine étape

Qualification **physique** Windows 10/11 (voir `PROMPTFORGE_V030_PHYSICAL_CHECKLIST.md`), puis gel Git validé (voir `PROMPTFORGE_V030_FREEZE_INVENTORY.md`). **Arrêt du développement de V0.03.00** après gel.