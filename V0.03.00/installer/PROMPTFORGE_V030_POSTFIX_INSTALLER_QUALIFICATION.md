# PROMPTFORGE V0.3.0 — POST-FIX INSTALLER QUALIFICATION (Lot 2 actualisé)

> **Date** : 2026-12-04
> **Mission** : reconstruire le véritable installateur Inno Setup après correctifs + vérifier les correctifs dans le livrable.
> **Périmètre** : Lot 2 uniquement. **Aucune** version/bump (`0.2.1`), **aucun** push/merge/PR/tag/release, **aucune** publication, **aucune** signature artificielle, **aucune** suppression d'artefacts historiques, **aucune** donnée réelle.
> **Statuts** : `PASS` / `FAIL` / `BLOCKED` / `NOT TESTED`.
> **Lot 1** : reste `QUALIFICATION PARTIELLE — RÉSERVES` (Win11 BLOCKED, reboot NOT TESTED, GUI visuel NOT TESTED, v1→v2 NOT TESTED). **Lots 3/4** : non autorisés.

## Phase A — Audit avant build

- État Git conforme : branche `fix/import-markdown-collision-protection`, HEAD `ddeee7f1e0502d74fc5fbc2841f003e11cffb18`, `main`/`origin/main` `b0c2091f3bf70a512ce790c1a515464d6ef57f5d`, tag `v0.2.1` `bc3ce8a75a75384fab90d074d6c63ddedbc53227`, version `0.2.1`.
- **Source corrigée confirmée** : `pid = p.id` (import Markdown accent-folding, `library.py`), `_slugify(..., fold_spaces=True)` catégorie, `max_size = MAX_PROMPT_JSON_BYTES`, `MAX_PROMPT_JSON_BYTES = 2*1024*1024`, `Function` morte retirée.
- **Tests ajoutés** : `test_import_markdown_accented_filename_id_is_folded`, `test_generate_category_with_space_is_normalized`.
- **Suite source** : `ruff` OK · `compileall` OK · **166 passed / 4 skipped** (PySide6 6.12.1 + 6.6.0).
- **Build utilise la source corrigée** : PyInstaller `--clean` + `--paths src`, frais (pas d'ancien wheel/cache).
- **Dépendances** : Python 3.12.10, `rich`, `PySide6 6.12.1`, PyInstaller 6.22.3, Inno Setup **6.7.3**.
- **Points d'entrée** : `promptforge`, `promptforge-gui` (lazy Qt, payload autonome).
- **Exclusions** : aucun prompt privé / `assets/library/prompts` packagé (`leaked_prompts=0`).

## Phase B — Build propre

- Répertoire temporaire isolé **`C:\Users\user\AppData\Local\Temp\opencode\pf-v030-postfix-build`** (frais, `--clean`, nouveaux work/dist/stage/out).
- **Ancien Lot-2 conservé** (non supprimé) : `...\pf-v030-installer\out\PromptForge-Setup-0.2.1.exe`.
- CLI + GUI reconstruits (PyInstaller onedir) → staging → **ISCC**.
- `PYTHONDONTWRITEBYTECODE=1`. Aucune version modifiée.

**Note reproductibilité** : `installer/build.ps1` fourni. Construction reproductible par environnement ; **pas** de garantie bit-pour-bit. Journaux de build : émis en console (`--clean`, `Successful compile`) ; pas de fuite.

### Nouvel artefact

| Champ | Valeur |
|---|---|
| Nom | `PromptForge-Setup-0.2.1-postfix.exe` |
| Chemin | `C:\Users\user\AppData\Local\Temp\opencode\pf-v030-postfix-build\out\PromptForge-Setup-0.2.1-postfix.exe` |
| Version app | **0.2.1** (métadonnée inchangée ; `-postfix` = label artefact, pas version commerciale) |
| Taille | **79 406 160** octets |
| **SHA-256** | `4397282F7D485D435DA0EDD74BC7DFB08714D33A4C546830943BAB660DB1E4F0` |

## Phase C — Correctifs vérifiés dans le livrable **installé** (pas seulement source)

App réellement installée silencieusement en env isolé + `PROMPTFORGE_DATA_DIR` synthétique.

### Test FR 1 — Import Markdown accentué — `PASS`

- `promptforge.exe import Développement.md --category dev` → `Imported 'X' (ID: developpement)`.
- Fichier `...\dev\developpement.json`. **Aucun** `d_veloppement.json`.
- `promptforge.exe import-markdown-many Révision.md Édition.md --category dev` → `Imported 2 markdown prompt(s)` ; `revision.json`, `edition.json`.
- Anti-collision intact (CLI `import` refuse collision, original inchangé).

### Test FR 2 — Catégorie avec espaces — `PASS`

- `promptforge.exe generate test --category "My Cat" --level mid --save` → catégorie **`my_cat`** ; `...\prompts\my_cat\test.json`.
- Généré `- Category: my_cat`. **Pas** de dossier `My Cat`.
- **Éditeur GUI** : non pilotable physiquement ici → `NOT TESTED` (cœur `generate` testé).

### Test JSON — limite 2 Mio lecture + écriture — `PASS`

- `MAX_PROMPT_JSON_BYTES = 2 MiB` unifié.
- **Écriture** : import Markdown >2 Mio → `Import error: File too large: big.json (2098499 bytes > 2097152 bytes maximum)` ; **aucun** `big.json` ; `seed.json` intact (SHA).
- **Lecture** : `*.json` >2 Mio déposé → `validate` `Failed to load big.json: File too large...` ; pas de crash ; autres prompts listés.
- **Pas** de fichier partiel ; **pas** de perte.

## Phase D — Qualification installateur (Windows 10 Pro 10.0.19045, synthétique isolé)

| # | Test | Résultat | Statut |
|---|---|---|---|
| 1 | Installation propre silencieuse | OK | PASS |
| 2 | CLI `--version` | `PromptForge v0.2.1` | PASS |
| 3 | `list` | OK | PASS |
| 4 | GUI native | démarrée, non plantée, tuée ; rendu visuel NOT TESTED | PASS / NOT TESTED visuel |
| 5 | Persistance (close+relaunch, prompts/favoris) | OK | PASS |
| 6 | Réinstallation par-dessus (update) | OK, `0.2.1` | PASS |
| 7 | Conservation données après update | SHA intact | PASS |
| 8 | Désinstallation silencieuse | app supprimée | PASS |
| 9 | Données conservées après désinstall | OK | PASS |
| 10 | Réinstallation après désinstallation | `0.2.1`, données intactes | PASS |

- **Pas** de donnée dans répertoire applicatif ; `PROMPTFORGE_DATA_DIR` externe ; `%APPDATA%\PromptForge` réel **non utilisé**.
- **GUI physique visuelle** : `NOT TESTED`. **Windows 11** : `BLOCKED`. **Reboot réel** : `NOT TESTED`. **v1→v2 versionné** : `NOT TESTED`. **Signature** : `NON SIGNÉ`.

## Phase E — Comparaison avec l'ancien installateur (Lot 2)

| Critère | Ancien Lot 2 | Nouveau post-fix |
|---|---|---|
| Nom | `PromptForge-Setup-0.2.1.exe` | `PromptForge-Setup-0.2.1-postfix.exe` |
| Version app | 0.2.1 | 0.2.1 (inchangée) |
| Taille | 79 406 790 | **79 406 160** |
| **SHA-256** | `2A40E8FEBBD02CBA679BB176F41FDD3DEF868DCBB10430347B1780F3025D27CB` | **`4397282F7D485D435DA0EDD74BC7DFB08714D33A4C546830943BAB660DB1E4F0`** |
| Payload | PyInstaller onedir PySide6 6.12.1 | idem |
| Dépendances | rich + PySide6 | idem |
| Correctifs FR / 2 MiB | **non** (pré-fix) | **oui** (vérifiés dans livrable) |
| Conservé | **oui** | nouveau ajouté |

- SHA différent (nouveau contenu). **Ancien jamais remplacé.**
- Payload = bytecode PyInstaller, pas sources `.py` ; comparaison par comportement + SHA/taille. `_find_library_dir` warning bénin (lib code-only vide).

## Phase F — Anomalies / réserves

- `_find_library_dir` warning bénin (PyInstaller + code-only lib).
- Encodage `•`/`é` rendu `�` dans capture PowerShell (non défaut app).
- **Non signé** (SmartScreen).
- **GUI physique visuelle**, dialogues, Win11, reboot, v1→v2, min Qt 6.6 GUI physique : `NOT TESTED` / `BLOCKED`.
- **GUI FR2** (éditeur `My Cat`) non piloté.
- `build.ps1` reproduit le build; pas de bit-pour-bit.
- `_badge` production-unused mais testé (échappement) conservé.

## Contrôle final

- version `0.2.1` ; branche `fix/import-markdown-collision-protection` ; HEAD `ddeee7f…` ; `main` `b0c2091…` ; tag `v0.2.1` `bc3ce8a…`. Inchangés.
- Anciens rapports/artefacts conservés. **Aucune donnée réelle touchée. Aucune publication.**

## Verdict

**INSTALLATEUR RECONSTRUIT + REQUALIFICATION ISOLÉE `PASS`.** Correctifs FR (#1 id import, #2 catégorie) + unification 2 MiB **démontrés dans le livrable installé**. **Non signé · non publié · non bumpé · `0.2.1`.** Lot 2 actualisé. **Lot 1 reste `QUALIFICATION PARTIELLE — RÉSERVES`. Lots 3/4 non autorisés.**
