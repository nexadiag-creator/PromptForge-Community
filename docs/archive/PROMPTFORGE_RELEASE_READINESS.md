> **Rapport historique, non maintenu.** Archivé le 2026-12-07 ; contenu conservé tel quel (état à la date du rapport).

# PromptForge Community v0.2.1 — Prêtitude à la release (Phase 3 clôturée)

## État technique actuel

### Head et branche
#### État historique — Phase 3 (avant création de la branche dédiée)
- Commit de référence : `cabc743b7189712eb9db815499249c14f2096187`
- Branche : `main`
- Working tree : modifications locales non committées (corrections Phase 1-3)

#### État historique — PR #3 (clôturée)
- Branche : `fix/phase3-hardening`
- Commit source (PR #3) : `5d183439d1510c3dfc3f002b47b8c96f9dabbf3a`
- Commit cible : `cabc743b7189712eb9db815499249c14f2096187` (main / v0.2.1)
- Pull Request : #3 — **MERGED** dans `main` (commit `4919ce2896223568fd74fa28c5f6adf724ceef73`).
- PR #4 (correction GUI) — **MERGED** dans `main` (commit `6625a4b2b7fb301c7e3ea05089ef495c3fb8f970`).

### Corrections appliquées (11 modifications)
1. **B2** : Éditeur — sauvegarde variantes avant changement (`editor.py`)
2. **B3** : ID déterministe (SHA-256 vs hash()) (`editor.py`)
3. **B4** : Correction format couleur Qt (`theme.py`, `_gui_app.py`)
4. **C1** : Export inclut system_prompt et notes (`library.py`)
5. **C2** : detect_variables inclut system_prompt (`models.py`)
6. **C3** : Générateur fusionne variables description + prompt_text (`generator.py`)
7. **C4** : save_prompt_json utilise fichiers tmp uniques (uuid) (`library.py`)
8. **A4** : _load_prompts_dir et _load_categories_fs vérifient les liens symboliques (`library.py`)
9. **A5** : _load_prompt_json limite la taille à 2 Mo (`library.py`)
10. **D1** : PySide6 en extra facultatif `[gui]` (`pyproject.toml`, `gui.py`, `_gui_app.py`, `editor.py`)
11. **Correction Windows** : normalisation chemins étendus dans `_resolve_within()` (`library.py`)

### Validation technique

Niveaux de preuve : **CONFIRMÉ** (preuve directe vérifiable ici), **RAPPORTÉ** (communiqué par OpenCode ou l'utilisateur, non reproduit dans cette passe), **NON VÉRIFIÉ** (contrôle non effectué), **RÉSERVE** (limite connue empêchant une qualification plus forte).

Les résultats ci-dessous sont **RAPPORTÉS** (Phase 3), sauf la divergence des assets GitHub, **CONFIRMÉE** via `gh release view` dans cette passe. Les contrôles réexécutés le 2026-12-03 sont détaillés dans `PROMPTFORGE_FINAL_CLOSURE_REPORT.md` : suite complète en venv propre `101 passed, 4 skipped`, Ruff et `pip check` OK.

| Validation | Résultat |
|---|---|
| Ruff | `All checks passed!` |
| Suite GUI (PySide6 6.12.1, offscreen) | `101 passed, 4 skipped in 23.96s` |
| Suite CLI-only (sans PySide6) | `68 passed, 14 skipped in 20.11s` |
| Tests ciblés Phase 3 | `17 passed, 1 skipped in 2.75s` |
| Installation CLI (wheel) | Réussie, `pip check` OK, PySide6 absent |
| Installation GUI (wheel + `[gui]`) | Réussie, PySide6 6.12.1 installé, `pip check` OK, smoke test `GUI_SMOKE_OK` |
| Build wheel | Construit (local, rapporté Phase 3), 41 465 octets, SHA-256 `45CD8554...` |
| Build sdist | Construit (local, rapporté Phase 3), 57 751 octets, SHA-256 `7D22A920...` |
| Divergence assets release GitHub v0.2.1 | **Expliquée (artefacts retrouvés)** : `gh release view` signale wheel 39 062 octets / SHA-256 `8b6bfb12...` et sdist 50 412 octets / SHA-256 `dd694106...` ; les builds locaux Phase 3 (41 465 / 57 751) ont été retrouvés hors dépôt et correspondent à un snapshot source ultérieur (`5d1834`/`4919ce`). Commit exact du build local non unique. |
| pip-audit | `No known vulnerabilities found` (paquet local non sur PyPI) |

**RÉSERVE — traçabilité des artefacts** : les fichiers `.whl` / `.tar.gz` des builds locaux ont été retrouvés **hors dépôt** (répertoire local d'artefacts `pf-dist-phase3`) ; leurs tailles et SHA-256 recalculés correspondent aux valeurs rapportées. Le wheel GitHub est équivalent au source du tag `cabc743` (normalisation CRLF) ; le build local correspond à un snapshot source ultérieur compatible avec `5d1834`/`4919ce`. Divergence expliquée ; le commit exact du build local n'est pas unique. Aucun asset remplacé.

### Risques résiduels
1. **Validation visuelle humaine** : non effectuée sur écran Windows réel.
2. **Version minimale PySide6** : testé uniquement avec 6.12.1 ; la borne `>=6.6` non validée.
3. **Windows 11** : non testé.
4. **Installateur Windows** : aucun installateur natif (EXE/MSI/MSIX) créé ni qualifié.
5. **Mises à jour / désinstallation / persistance** : non testées.
6. **Manifeste WinGet** : aucun créé ni validé (nécessite installateur Windows réel avec URL/SHA-256).
7. **PyPI** : nom `promptforge` signalé comme occupé par un tiers (état de référence, **non re-vérifié en direct**) ; `promptforge-community` candidat non réservé ; `NexaDiag.PromptForgeCommunity` candidat WinGet non soumis.

### Positionnement
- PromptForge Community est un espace de travail **gratuit et local-first** pour structurer, organiser, versionner et réutiliser des prompts.
- Il **n'exécute pas** de requêtes LLM et **n'évalue pas** les sorties de modèles.

### Compatibilité
- **Descendante** : Oui. Les données créées avec v0.2.1 restent lisibles après corrections.
- **Champs manquants** : Les exports incluent maintenant system_prompt et notes ; imports compatibles.
- **IDs** : Déterministes via SHA-256 ; IDs existants inchangés (correction pour nouveaux IDs).
- **Variables** : Détection inclut system_prompt ; prompts existants recomplétés au rechargement.
- **Symlinks** : Ignorés dans `_load_prompts_dir` et `_load_categories_fs` avec avertissement log.
- **Taille JSON** : Fichiers > 2 Mo déclenchent `PromptValidationError` lors du chargement.
- **PySide6** : Installation CLI sans PySide6 possible ; GUI via `python -m pip install -e ".[gui]"`.

## Interprétation des verdicts — Phase 3 et Phase 5

Le verdict **GO SOUS CONDITIONS** ci-dessous est le verdict historique de préparation technique Phase 3, fondé sur des résultats rapportés. Il ne constitue ni une approbation de distribution générale, ni une qualification Windows native, ni le verdict de clôture documentaire Phase 5.

La Phase 5 documentaire utilise son propre verdict : **DOCUMENTATION PARTIELLEMENT CORRIGÉE — RÉSERVES**. Ces évaluations portent sur des périmètres et des dates différents et ne doivent pas être fusionnées.

## Verdict historique Phase 3
**GO SOUS CONDITIONS** — Sur la base de résultats **RAPPORTÉS** (non reproduits indépendamment dans cette passe), le code local est décrit comme techniquement prêt avec les corrections de sécurité, fiabilité et packaging appliquées. La release publique v0.2.1 reste intacte. **NON VÉRIFIÉ** : qualification Windows physique, installation/désinstallation/persistance.

Conditions **obligatoires** avant une éventuelle candidate v0.2.2 :
1. Créer et qualifier un installateur Windows natif (EXE/MSI/MSIX) avec installation, mise à jour, désinstallation, persistance données.
2. Valider visuellement la GUI sur écran Windows (Windows 10 et 11).
3. Tester la version minimale `PySide6>=6.6` compatible.
4. Préparer un manifeste WinGet avec artefacts réels (URL + SHA-256 vérifiés) et valider localement.
5. Décider d'un nom PyPI (éviter `promptforge`, signalé occupé par un tiers — état de référence non re-vérifié en direct) ; `promptforge-community` reste un candidat non réservé, et préparer la publication si souhaité.

Documentation désormais présente dans ce dossier :
- Les commandes CLI et GUI sont documentées ci-dessous ; cela ne vaut pas qualification sur une machine Windows physique.

Condition restant à traiter avant une candidate :
- Valider les scénarios de mise à jour depuis v0.2.1.

## Chemin vers v0.2.2
Une future candidate v0.2.2 doit inclure :
- Installateur Windows qualifié.
- Manifeste WinGet prêt pour soumission (sans la soumettre).
- Métadonnées version mises à jour (si autorisation de publication).
- Tests de régression complets sur les deux suites.

## Rapports associés
- `PROMPTFORGE_REMEDIATION_REPORT.md`
- `PROMPTFORGE_TEST_REPORT.md`
- `PROMPTFORGE_WINGET_DISTRIBUTION_PLAN.md`
- `PROMPTFORGE_V0.2.1_AUDIT_CONTRADICTOIRE.md`

## État de la distribution Windows / WinGet / UniGetUI / PyPI
- **Paquet Windows** : Non créé.
- **Manifeste WinGet** : Non créé.
- **Visibilité UniGetUI** : Non confirmée (dépend WinGet + PyPI).
- **Installation CLI rapportée** : Oui (**RAPPORTÉ**) — installation locale `python -m pip install -e .` OK (développement).
- **Installation GUI rapportée** : Oui (**RAPPORTÉ**) — installation locale `python -m pip install -e ".[gui]"` OK (développement).
- **PyPI** : nom `promptforge` occupé par un tiers (état de référence du projet, non re-vérifié en direct) ; PromptForge Community n'est pas publié sur PyPI. Les noms `promptforge-community` et `NexaDiag.PromptForgeCommunity` sont des candidats non réservés.

## Installation
### Installation CLI (recommandée)
```bash
python -m pip install -e .
```
Installation légère (~10 Mo), fonctionnalités CLI et traitement de base.

### Installation GUI (optionnelle)
```bash
python -m pip install -e ".[gui]"
```
Ajoute PySide6 (~150 Mo) et active l'interface graphique complète.

### Vérification
```bash
promptforge --version
promptforge stats
promptforge-gui  # message explicite + code 2 si PySide6 absent
```

## Conditions avant création de la candidate v0.2.2
1. Installateur Windows qualifié (voir §7–8 plan WinGet).
2. Validation visuelle GUI sur Windows 10/11.
3. Test `PySide6>=6.6` minimal.
4. Manifeste WinGet préparé avec artefacts réels.
5. Décision nom PyPI et procédure publication (Trusted Publishing recommandée).
6. Autorisation explicite de publication (commit, tag, release, PyPI, WinGet PR).

**Aucune publication ne doit être effectuée sans autorisation explicite.**