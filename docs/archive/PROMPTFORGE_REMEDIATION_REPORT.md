> **Rapport historique, non maintenu.** Archivé le 2026-12-07 ; contenu conservé tel quel (état à la date du rapport).

# PromptForge Community v0.2.1 — Rapport de remédiation technique (Phase 3 clôturée)

## État initial historique — Phase 3

> Cette section décrit l'état observé au début des travaux Phase 1–3. Elle ne décrit pas l'état actuel du working tree ni la branche courante de la PR documentaire Phase 5.

- Dépôt : checkout local de PromptForge Community (chemin absolu retiré de la documentation publique)
- Commit de référence : `cabc743b7189712eb9db815499249c14f2096187`
- Branche : `main`
- Version : v0.2.1 (release publique inchangée)
- Working tree : modifications locales non commitées

## Corrections appliquées (Phase 1–3)

### 1. B2 — Perte modifications non sauvegardées (`editor.py`)
**Problème :** Lors du changement de variante dans l'éditeur, les modifications apportées au prompt, notes ou system_prompt n'étaient pas sauvegardées avant de charger une autre variante, entraînant une perte de données utilisateur.

**Correction :**
- `_on_variant_selected()` appelle maintenant `self._save_current_variant()` en tout premier lieu pour sauvegarder les modifications en cours avant de changer de variante.
- `_refresh_variant_list()` préserve la sélection actuelle de l'utilisateur au lieu de forcer systématiquement `setCurrentRow(0)`. La méthode sauvegarde l'indice de sélection courant avant de vider la liste et tente de le restaurer ; si l'indice n'est plus valide (plus de variantes), elle fallback sur la ligne 0.
- Refonte complète avec `_current_variant_row`, `_load_variant()`, `_refresh_variant_list(select_row=None)` pour gérer correctement la transition.

**Fichiers modifiés :** `V0.02.00/src/promptforge/editor.py`

### 2. B3 — ID non déterministe (`editor.py`)
**Problème :** La fonction `_auto_id()` utilisait `hash(text) % 10000`, dont la valeur Python est non déterministe entre différentes exécutions du script (randomisation par sécurité à partir de Python 3.3+). Le même titre pouvait générer des IDs différents à chaque lancement.

**Correction :**
- Remplacé `hash(text) % 10000` par `hashlib.sha256(text.encode('utf-8')).hexdigest()[:8]`, qui produit un identifiant déterministe identique pour le même texte à chaque exécution.
- Même correction appliquée au fallback de `_save()` qui utilisait encore `hash()`.

**Fichiers modifiés :** `V0.02.00/src/promptforge/editor.py`, import `hashlib` ajouté.

### 3. B4 — Format couleur Qt (`theme.py`, `_gui_app.py`)
**Problème :** `QColor("#58a6ff33")` interprétait la valeur comme `#AARRGGBB` (alpha préfixé) produisant une couleur incorrecte (vert au lieu du bleu attendu).

**Correction :**
- `ACCENT_GLOW = "#58a6ff33"` conservé pour les feuilles de style CSS (`#RRGGBBAA`).
- Nouveau `ACCENT_GLOW_QT = "#3358a6ff"` utilisé pour `QColor` (Qt attend `#AARRGGBB`).
- Le delegate utilise désormais `QColor(ACCENT_GLOW_QT)`.

**Fichiers modifiés :** `V0.02.00/src/promptforge/theme.py`, `V0.02.00/src/promptforge/_gui_app.py`

### 4. C1 — Export incomplet de données (`core/library.py`)
**Problème :** `export_prompts()` n'exportait que le champ `prompt` de chaque variante, faisant disparaître `system_prompt` et `notes`.

**Correction :**
- Ajout de sections `**System Prompt:**` et `**Notes:**` dans le fichier exporté (Markdown/Text), uniquement si ces champs contiennent du contenu non vide.

**Fichier modifié :** `V0.02.00/src/promptforge/core/library.py`

### 5. C2 — Détection variables incomplète (`core/models.py`)
**Problème :** `Prompt.detect_variables()` ne prenait en compte que le champ `prompt` des variantes, ignorant le `system_prompt`.

**Correction :**
- La méthode détecte maintenant les variables tant dans `prompt` que dans `system_prompt` de chaque variante.
- Si un `llm_key` est spécifié, on analyse les deux champs de cette variante.
- Sans `llm_key`, on analyse toutes les variantes pour les deux champs.

**Fichier modifié :** `V0.02.00/src/promptforge/core/models.py`

### 6. C3 — Court-circuit logique générateur (`generator.py`)
**Problème :** `variables = _detect_variables(description) or _detect_variables(prompt_text)` utilisait un court-circuit : si `description` contenait des variables, on n'analysait jamais `prompt_text`.

**Correction :**
- Remplacé par une union d'ensembles : `detected_desc = set(_detect_variables(description))`, `detected_prompt = set(_detect_variables(prompt_text))`, puis `variables = sorted(detected_desc | detected_prompt)`.

**Fichier modifié :** `V0.02.00/src/promptforge/generator.py`

### 7. C4 — Écriture concurrentielle (`core/library.py`)
**Problème :** `save_prompt_json()` utilisait un fichier temporaire au nom fixe `.tmp`, causant des collisions en cas d'écritures concurrentes.

**Correction :**
- Nom de fichier temporaire unique : `out_path.with_name(f".{out_path.name}.tmp.{uuid.uuid4().hex[:8]}")`.
- Import `uuid` ajouté.

**Fichier modifié :** `V0.02.00/src/promptforge/core/library.py`

### 8. A4 — Protection contre les liens symboliques (`core/library.py`)
**Problème :** `_load_prompts_dir` et `_load_categories_fs` ne vérifiaient pas les liens symboliques, risquant de suivre des liens vers des emplacements externes.

**Correction :**
- Contrôle `is_symlink()` ajouté dans les deux méthodes ; les liens symboliques sont ignorés avec un avertissement log.

**Fichier modifié :** `V0.02.00/src/promptforge/core/library.py`

### 9. A5 — Limite de taille JSON (`core/library.py`)
**Problème :** Aucune limite de taille lors de la lecture des fichiers JSON, exposition à un DoS.

**Correction :**
- `_load_prompt_json()` vérifie la taille du fichier (plafond 2 Mo) **dans** le bloc `try`.
- Si `path.stat().st_size > 2 * 1024 * 1024`, une `PromptValidationError` est levée, attrapée et journalisée dans `_load_errors` ; le chargement global ne plante pas.

**Fichier modifié :** `V0.02.00/src/promptforge/core/library.py`

### 10. D1 — PySide6 réellement facultatif (`pyproject.toml`, `gui.py`, `_gui_app.py`, `editor.py`)
**Problème :** PySide6 était dépendance obligatoire (~150 Mo) même pour usage CLI seul.

**Correction :**
- Retiré `PySide6>=6.6` de `dependencies` dans `pyproject.toml`.
- Conservé dans l'extra `gui = ["PySide6>=6.6"]`.
- Nouveau module `V0.02.00/src/promptforge/_gui_app.py` : implémentation Qt complète avec imports directs.
- `V0.02.00/src/promptforge/gui.py` : lanceur mince à import paresseux ; `main()` affiche un message explicite et retourne le code 2 si PySide6 absent/inutilisable ; `__getattr__` expose `PromptForgeGUI`.
- `editor.py` : imports directs PySide6 restaurés (le CLI ne l'importe jamais).

**Fichiers modifiés :** `V0.02.00/pyproject.toml`, `V0.02.00/src/promptforge/gui.py`, `V0.02.00/src/promptforge/_gui_app.py` (nouveau), `V0.02.00/src/promptforge/editor.py`

### 11. Correction Windows supplémentaire (`core/library.py`)
**Problème :** `Path.resolve()` renvoyait un chemin étendu `\\?\...` pour un sous-dossier inexistant, faisant échouer la sauvegarde d'une nouvelle catégorie.

**Correction :**
- `_resolve_within()` normalise désormais le préfixe `\\?\` et utilise `os.path.normcase` pour les comparaisons de containment.

**Fichier modifié :** `V0.02.00/src/promptforge/core/library.py`

## Tests de validation correspondants

| Correction | Test(s) de validation |
|---|---|
| B2, B3 | `tests/test_phase3_hardening.py::test_editor_variant_switch_saves_old_row_and_persists`, `test_editor_add_and_remove_variant_keep_selection`, `test_auto_id_fallback_is_deterministic`, `test_save_id_fallback_is_deterministic` |
| B4 | `test_accent_glow_qt_constant_is_the_intended_colour`, `test_gui_delegate_uses_the_qt_glow_constant` |
| C1 | `test_export_includes_system_prompt_and_notes` (paramétré md/txt) |
| C2 | `test_detect_variables_includes_system_prompt` |
| C3 | `test_generate_unions_description_and_prompt_variables` |
| C4 | `test_concurrent_saves_are_isolated_and_leave_no_temp_files` |
| A4 | `test_symlink_detection_is_enforced_independently_of_os_privileges`, `test_symlinked_prompt_files_and_categories_are_ignored` |
| A5 | `test_json_size_limit_boundaries_and_bad_files` |
| D1 | `test_gui_without_pyside6_reports_clear_message`, `test_cli_runs_without_pyside6` (sous-processus isolés) |
| Correction Windows | implicite via tests de sauvegarde |

## Résultats de validation RAPPORTÉS (Phase 3 — non reproduits dans cette passe)

Tous les résultats et tailles/checksums de builds locaux ci-dessous sont des éléments historiques rapportés. Ils ne représentent pas une exécution de tests ni une reconstruction d'artefacts pendant la Phase 5. Les contrôles réexécutés le 2026-12-03 sont consignés dans `PROMPTFORGE_FINAL_CLOSURE_REPORT.md`.

Niveaux de preuve : **CONFIRMÉ** (preuve directe), **RAPPORTÉ** (communiqué, non reproduit ici), **NON VÉRIFIÉ**, **RÉSERVE**.

- **Ruff** : `All checks passed!` sur `src` et `tests` (**RAPPORTÉ**).
- **Suite GUI (PySide6 6.12.1, `QT_QPA_PLATFORM=offscreen`)** : `101 passed, 4 skipped in 23.96s`.
- **Suite CLI-only (sans PySide6)** : `68 passed, 14 skipped in 20.11s`.
- **Tests ciblés Phase 3** (`test_phase3_hardening.py`) : `17 passed, 1 skipped in 2.75s`.
- **Installation CLI propre depuis les sources** : `pip check` OK, PySide6 absent, `promptforge --version`/`stats` fonctionnels, `promptforge-gui` message explicite + code 2.
- **Installation GUI propre depuis les sources + `[gui]`** : PySide6 6.12.1 installé, `pip check` OK, smoke test Qt réel (`GUI_SMOKE_OK`).
- **Build (Phase 3)** : wheel `promptforge-0.2.1-py3-none-any.whl` (41 465 octets, SHA-256 `45CD8554266DBB33A1520EF29C96326FDA792C02BDF0538EE17EB280432A0B6B`), sdist `promptforge-0.2.1.tar.gz` (57 751 octets, SHA-256 `7D22A9203B85E8B9058157F07FE00C03234CE6AAF6015860AD28DB85EEBC3881`). Fichiers retrouvés hors dépôt (`pf-dist-phase3`) ; tailles et empreintes recalculées identiques aux valeurs rapportées.
- **Divergence avec les assets GitHub (expliquée)** : les assets de la release `v0.2.1` observés via `gh release view` présentent des tailles/digests différents (wheel 39 062 octets, SHA-256 `8b6bfb12a76b4099a5cdcf0577e443d2eafd034392a7254180a7c44d675357f2` ; sdist 50 412 octets, SHA-256 `dd6941061dc96266e50d6ebf4da64c9705335c7e390c28ff5d77ec79296de46b`). Le wheel GitHub est équivalent au source du tag `cabc743` (normalisation CRLF) ; le build local provient d'un snapshot source ultérieur compatible avec `5d1834`/`4919ce`. Commit exact du build local **NON VÉRIFIÉ** ; aucun asset remplacé.
- **pip-audit** : `No known vulnerabilities found` (paquet local non audité car absent de PyPI).

## Limites de qualification restantes

- Validation visuelle humaine sur écran Windows.
- Validation de la version minimale `PySide6>=6.6` (testé uniquement 6.12.1).
- Validation sur Windows 11.
- Création et qualification complète d'un installateur Windows (EXE/MSI/MSIX).
- Tests installation, mise à jour, désinstallation, persistance des données utilisateur.
- Préparation et validation d'un manifeste WinGet réel (URL/SHA-256 d'un installateur Windows).
- Aucune soumission WinGet / PyPI effectuée.

## Positionnement
- PromptForge Community est un espace de travail **gratuit et local-first** pour structurer, organiser, versionner et réutiliser des prompts.
- Il **n'exécute pas** de requêtes LLM et **n'évalue pas** les sorties de modèles.

## Non corrigés (hors scope)

- D2–D5 : Packaging avancé, CI, documentation.
- Réservation des noms `promptforge-community` (PyPI) et `NexaDiag.PromptForgeCommunity` (WinGet).

La release publique v0.2.1 (tag `v0.2.1`, commit `cabc743b7189712eb9db815499249c14f2096187`) reste intacte.