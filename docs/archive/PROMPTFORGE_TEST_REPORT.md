> **Rapport historique, non maintenu.** Archivé le 2026-12-07 ; contenu conservé tel quel (état à la date du rapport).

# PromptForge Community v0.2.1 — Rapport de tests (Phase 3 clôturée)

## Environnement de test
- Système : Windows 10 hôte, environnement WSL (la version WSL1/WSL2 n'est pas établie par le relevé disponible), Python 3.12.10
- PySide6 : Indisponible dans cet environnement de base (installable localement via `python -m pip install -e ".[gui]"`)
- Dépendances installées : ruff 0.17.6, pytest 9.2.0, rich 15.0.0

## Tests exécutés (résultats RAPPORTÉS de Phase 3)

Niveaux de preuve : **CONFIRMÉ** (preuve directe vérifiable ici), **RAPPORTÉ** (communiqué par OpenCode ou l'utilisateur, non reproduit dans cette passe), **NON VÉRIFIÉ** (contrôle non effectué), **RÉSERVE** (limite connue empêchant une qualification plus forte). Les résultats ci-dessous sont les valeurs **RAPPORTÉES** de la Phase 3. Les contrôles réellement réexécutés le 2026-12-03 sont consignés dans `PROMPTFORGE_FINAL_CLOSURE_REPORT.md` ; la suite GUI y a été reproduite à l'identique en nombre (`101 passed, 4 skipped`).

### 1. Ruff (linting)
- Résultat : `All checks passed!` sur `src` et `tests`.
- Fichiers contrôlés : `V0.02.00/src/promptforge/`, `V0.02.00/tests/`.

### 2. Suite GUI avec PySide6
- Environnement : `QT_QPA_PLATFORM=offscreen`, PySide6 6.12.1 installé.
- Résultat : `101 passed, 4 skipped in 23.96s`.
- Tests inclus : toutes les suites GUI (variantes, sauvegarde, couleurs, rechargements, symlinks, taille JSON, export, variables, écritures concurrentes, tests sans PySide6).

### 3. Suite CLI-only (sans PySide6)
- Environnement : installation de base `python -m pip install .` (sans `gui` extra).
- Résultat : `68 passed, 14 skipped in 20.11s`.
- Tests inclus : toutes les suites CLI (filtrage, génération, sauvegarde, variables, export, stats, CLI sans GUI).

### 4. Tests ciblés Phase 3 (`tests/test_phase3_hardening.py`)
- Résultat : `17 passed, 1 skipped in 2.75s`.
- Tests inclus : 
  - `test_editor_variant_switch_saves_old_row_and_persists`
  - `test_editor_add_and_remove_variant_keep_selection`
  - `test_auto_id_fallback_is_deterministic`
  - `test_save_id_fallback_is_deterministic`
  - `test_accent_glow_qt_constant_is_the_intended_colour`
  - `test_gui_delegate_uses_the_qt_glow_constant`
  - `test_gui_reloads_are_idempotent`
  - `test_gui_class_is_exposed_through_the_lazy_wrapper`
  - `test_symlink_detection_is_enforced_independently_of_os_privileges`
  - `test_symlinked_prompt_files_and_categories_are_ignored`
  - `test_json_size_limit_boundaries_and_bad_files`
  - `test_export_includes_system_prompt_and_notes`
  - `test_detect_variables_includes_system_prompt`
  - `test_generate_unions_description_and_prompt_variables`
  - `test_concurrent_saves_are_isolated_and_leave_no_temp_files`
  - `test_gui_without_pyside6_reports_clear_message`
  - `test_cli_runs_without_pyside6`

### 5. Installation CLI propre depuis les sources
- `python -m pip install .` (depuis le répertoire `V0.02.00`) : aucune dépendance cassée.
- PySide6 absent.
- `promptforge --version` : `PromptForge v0.2.1`.
- `promptforge stats` : fonctionne avec une bibliothèque vide.
- `promptforge-gui` : message explicite et code de sortie 2.

### 6. Installation GUI propre depuis les sources
- `python -m pip install -e ".[gui]"` : installe PySide6 6.12.1 et ses dépendances.
- `pip check` : aucune dépendance cassée.
- Smoke test Qt réel : `GUI_SMOKE_OK` (fenêtre, un prompt chargé, sélection, fermeture).

### 7. Build réel
- Wheel : `promptforge-0.2.1-py3-none-any.whl` (41 465 octets, SHA-256 `45CD8554266DBB33A1520EF29C96326FDA792C02BDF0538EE17EB280432A0B6B`) — **fichier historique retrouvé hors dépôt (`pf-dist-phase3`) ; empreinte recalculée identique**.
- Sdist : `promptforge-0.2.1.tar.gz` (57 751 octets, SHA-256 `7D22A9203B85E8B9058157F07FE00C03234CE6AAF6015860AD28DB85EEBC3881`) — **fichier historique retrouvé hors dépôt ; empreinte recalculée identique**.
- **Divergence constatée (expliquée)** : les assets de la release GitHub `v0.2.1` observés via `gh release view` (2 assets uploadés) présentent des tailles/digests différents (wheel 39 062 octets, SHA-256 `8b6bfb12a76b4099a5cdcf0577e443d2eafd034392a7254180a7c44d675357f2` ; sdist 50 412 octets, SHA-256 `dd6941061dc96266e50d6ebf4da64c9705335c7e390c28ff5d77ec79296de46b`). Les fichiers Phase 3 ont été retrouvés hors dépôt avec les empreintes rapportées. Le wheel GitHub est équivalent au source du tag `cabc743` (CRLF normalisé) ; le build local provient d'un snapshot ultérieur compatible avec `5d1834`/`4919ce`. **RÉSERVE** : commit exact du build local non unique ; aucun asset remplacé.

### 8. pip-audit
- Résultat : `No known vulnerabilities found`.
- Le paquet local `promptforge` n'est pas audité par PyPI (non publié).

## Limites de qualification restantes
- Validation visuelle humaine sur écran Windows.
- Validation de la version minimale `PySide6>=6.6`.
- Validation sur Windows 11.
- Test complet d'un installateur Windows (EXE/MSI/MSIX).
- Tests installation, mise à jour, désinstallation, persistance des données utilisateur.
- Préparation et validation d'un manifeste WinGet réel (URL/SHA-256 d'un installateur Windows).

## Positionnement
- PromptForge Community est un espace de travail **gratuit et local-first** pour structurer, organiser, versionner et réutiliser des prompts.
- Il **n'exécute pas** de requêtes LLM et **n'évalue pas** les sorties de modèles.

## Non exécutés (limitation d'environnement)
- Tests GUI/éditeur nécessitant un écran réel (pas offscreen).
- Tests de persistance sur système de fichiers avec bibliothèque de prompts.
- Tests d'export/import réels avec création de fichiers physiques (hors scope).

## Résumé
- Ruff : OK.
- Tests GUI : 101 passed, 4 skipped.
- Tests CLI : 68 passed, 14 skipped.
- Tests ciblés : 17 passed, 1 skipped.
- Installation CLI : OK.
- Installation GUI : OK.
- Build : wheel et sdist Phase 3 **CONFIRMÉS** (fichiers retrouvés hors dépôt ; tailles/SHA-256 recalculés identiques aux valeurs rapportées). Le wheel GitHub est équivalent au source du tag `cabc743` (CRLF normalisé) ; le build local provient d'un snapshot ultérieur compatible avec `5d1834`/`4919ce`. Commit exact du build local **NON VÉRIFIÉ** ; aucun asset remplacé.
- Audits : pip-audit OK.
- Aucun test existant n'a été cassé par les corrections.