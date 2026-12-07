> **Rapport historique, non maintenu.** Archivé le 2026-12-07 ; contenu conservé tel quel (état à la date du rapport).

# PROMPTFORGE COMMUNITY — Rapport final de clôture globale

> **Date** : 2026-12-03
> **Branche** : `docs/promptforge-phase5-closure`
> **Pull Request** : #5 — ouverte, non fusionnée
> **Portée** : synchronisation local ↔ GitHub, audit technique local, tests réels, réconciliation des artefacts v0.2.1, cohérence documentaire et qualification finale.

---

## Niveaux de preuve utilisés

| Niveau | Définition |
|---|---|
| **CONFIRMÉ** | Preuve directe, commande ou sortie observable dans cette passe. |
| **RAPPORTÉ** | Résultat historique communiqué (Phase 3 ou passes antérieures), non reproduit indépendamment ici. |
| **NON VÉRIFIÉ** | Contrôle impossible ou non exécuté dans l'environnement disponible. |
| **ÉCHEC** | Contrôle exécuté et échoué, avec cause documentée. |

---

## 1. Résumé exécutif

La branche documentaire `docs/promptforge-phase5-closure` a été resynchronisée avec GitHub, la PR #5 a été mise à jour sans fusion, les documents ont été corrigés sur les points factuellement vérifiables, et des contrôles techniques réels ont été exécutés sur l'état courant du dépôt.

Points confirmés :

- `main` reste à `6625a4b2b7fb301c7e3ea05089ef495c3fb8f970`.
- Le tag `v0.2.1` et la release `v0.2.1` sont intacts (2 assets, tailles et SHA-256 inchangés).
- La PR #5 est **ouverte** et **non fusionnée**.
- L'installation CLI propre depuis les sources fonctionne, y compris le message explicite et le code de sortie 2 de `promptforge-gui` lorsque PySide6 est absent.
- Ruff passe sur `src` et `tests`.
- Les assets GitHub sont cohérents avec le tag `v0.2.1` ; les builds locaux historiques ont été retrouvés hors dépôt et leurs SHA-256 correspondent aux valeurs rapportées.

Limites majeures :

- La qualification Windows physique (écran réel, installation/désinstallation/mise à jour/persistance) n'a pas été réalisée.
- La version minimale déclarée `PySide6>=6.6` n'a pas été validée.
- L'environnement Python global de la machine présente une installation PySide6 cassée (DLL), ce qui empêche d'y exécuter la suite GUI ; une vérification en environnement virtuel propre est documentée ci-dessous.
- Aucun installateur natif Windows ni manifeste WinGet n'est qualifié.
- Le nom PyPI `promptforge` reste signalé comme occupé par un tiers, non revérifié en direct.

### Verdict global

**QUALIFICATION INCOMPLÈTE**

Ce verdict global porte sur la qualification produit. Il ne remplace pas le verdict documentaire antérieur `DOCUMENTATION PARTIELLEMENT CORRIGÉE — RÉSERVES`, qui reste valable pour la seule clôture documentaire de la Phase 5.

---

## 2. État initial local et distant

| Élément | Valeur constatée | Preuve |
|---|---|---|
| Branche locale active | `docs/promptforge-phase5-closure` | CONFIRMÉ |
| HEAD local au début de la passe | `ab1e91dd5a3417583e508d78bd55c0cdd0c3e4f3` | CONFIRMÉ |
| HEAD distant de la branche au début | `3c23069fa22340dc40b936ae024e7c7f3bedca47` | CONFIRMÉ (`git fetch` / `git ls-remote`) |
| Working tree initial | `M README.md` (modification locale préexistante) | CONFIRMÉ |
| `main` local et distant | `6625a4b2b7fb301c7e3ea05089ef495c3fb8f970` | CONFIRMÉ |
| Tag `v0.2.1` | objet `bc3ce8a75a75384fab90d074d6c63ddedbc53227` → commit `cabc743b7189712eb9db815499249c14f2096187` | CONFIRMÉ |
| PR #5 | `OPEN`, head `ab1e91d`, 7 fichiers `.md` | CONFIRMÉ |
| CI sur `ab1e91d` | 2 checks `SUCCESS` | CONFIRMÉ |

---

## 3. Synchronisation descendante GitHub → local

1. `git fetch origin` exécuté.
2. Le distant avait avancé de `ab1e91d` à `3c23069` (9 commits documentaires légitimes).
3. Le `README.md` local modifié était une régression du texte validé (mention obsolète d'assets « en préparation », commande d'installation dégradée, option GUI absente).
4. Conformément à la règle de préservation, cette modification locale a d'abord été sauvegardée **hors dépôt** (copie du fichier et patch, SHA-256 de la copie : `66DCD0A6574134152D0479849B481BF7F4177B44CA941BD28AACD3353FE4D74E`).
5. Le fichier de travail a ensuite été remis sur la version distante, puis la branche a été avancée en **fast-forward** vers `3c23069`.
6. Aucun `reset --hard`, aucun rebase destructif, aucun force-push, aucun stash arbitraire, aucune suppression de branche.

**Résultat** : HEAD local = HEAD distant = `3c23069fa22340dc40b936ae024e7c7f3bedca47`, working tree propre avant les corrections documentaires de cette passe. **CONFIRMÉ**.

> Note de transparence : la régression locale du `README.md` n'a pas été publiée. Elle reste récupérable depuis la sauvegarde hors dépôt mentionnée ci-dessus.

---

## 4. Synchronisation montante local → GitHub

Les corrections de cette passe sont documentaires et appartiennent au périmètre PromptForge Community :

- création de ce rapport final ;
- retrait d'un chemin absolu local de `PROMPTFORGE_REMEDIATION_REPORT.md` ;
- correction de la réserve « artefacts locaux absents » dans les rapports, les fichiers historiques ayant été retrouvés hors dépôt ;
- clarification dans `README.md` de la distinction entre le wheel publié `v0.2.1` (tag `cabc743`, PySide6 inclus) et le code source de `main` (correctifs post-release, extra `[gui]` optionnel) ;
- séparation explicite des résultats Phase 3 **RAPPORTÉS** et des contrôles **CONFIRMÉS** de cette passe.

Le commit final est poussé sur la branche existante `docs/promptforge-phase5-closure`, sans force-push et sans nouvelle PR. Le SHA exact du commit portant ce rapport est celui visible dans la PR #5 et via `git log -1` sur la branche.

---

## 5. État final des branches et commits

| Référence | Valeur | Statut |
|---|---|---|
| `docs/promptforge-phase5-closure` | commit final portant ce rapport (voir PR #5) | Poussé, sans force-push |
| `main` | `6625a4b2b7fb301c7e3ea05089ef495c3fb8f970` | **Inchangé** |
| Tag `v0.2.1` | objet `bc3ce8a7…` → commit `cabc743b…` | **Inchangé** |
| PR #5 | ouverte, head = commit final, non fusionnée | **OPEN** |

Le commit de base documentaire avant ce rapport est `3c23069fa22340dc40b936ae024e7c7f3bedca47`.

---

## 6. Modifications apportées

| Fichier | Nature | Portée |
|---|---|---|
| `PROMPTFORGE_FINAL_CLOSURE_REPORT.md` | Nouveau | Rapport final unique et daté de la clôture globale. |
| `README.md` | Modifié | Distinction release `v0.2.1` (tag `cabc743`, PySide6 inclus) vs source `main` (correctifs post-release, extra `[gui]`). |
| `PROMPTFORGE_REMEDIATION_REPORT.md` | Modifié | Chemin absolu local retiré de la documentation publique. |
| `PROMPTFORGE_PHASE5_FINAL_REPORT.md` | Modifié | Réserve « artefacts absents » corrigée : fichiers historiques retrouvés hors dépôt. |
| `PROMPTFORGE_RELEASE_READINESS.md` | Modifié | Même correction de traçabilité des artefacts. |
| `PROMPTFORGE_TEST_REPORT.md` | Modifié | Même correction et renvoi vers les contrôles réels de cette passe. |
| `PROMPTFORGE_V0.2.1_AUDIT_CONTRADICTOIRE.md` | Modifié | Note de périmètre : audit historique, correctifs postérieurs au tag `v0.2.1`, renvoi au verdict global. |

**Aucun** fichier applicatif (`V0.02.00/src`), **aucun** test (`V0.02.00/tests`), **aucune** dépendance, **aucun** workflow CI, **aucun** asset ou binaire de release n'a été modifié.

---

## 7. Tests exécutés et résultats exacts

### 7.1 Environnement

| Élément | Valeur | Statut |
|---|---|---|
| Système | Windows 10 hôte | CONFIRMÉ |
| Python | 3.12.10 | CONFIRMÉ |
| pip | 26.3 | CONFIRMÉ |
| PySide6 global | paquet namespace incomplet ; `QtCore`/`QtWidgets` échouent au chargement DLL | ÉCHEC (environnement) |
| Environnement virtuel CLI propre | créé hors dépôt | CONFIRMÉ |
| Environnement virtuel GUI + dev propre | créé hors dépôt ; PySide6 6.12.1 importable (`QtWidgets OK`) | CONFIRMÉ |

### 7.2 Résultats

| Contrôle | Commande | Résultat | Statut |
|---|---|---|---|
| Ruff | `python -m ruff check src tests` | `All checks passed!` | **CONFIRMÉ** |
| Suite complète (environnement global) | `QT_QPA_PLATFORM=offscreen python -m pytest -q` | `2 skipped, 1 error in 3.86s` — `ImportError: DLL load failed while importing QtWidgets` | **ÉCHEC** (PySide6 global cassé) |
| Tests ciblés durcissement (environnement global) | `python -m pytest -q tests/test_phase3_hardening.py` | `3 failed, 9 passed, 1 skipped, 5 errors in 7.68s` — même cause DLL | **ÉCHEC** (environnement) |
| `pip check` global | `python -m pip check` | conflits `packaging` dans `build` / `virtualenv` | **ÉCHEC** (environnement global, sans lien avec PromptForge) |
| `pip-audit` global | `python -m pip_audit --format columns` | 6 vulnérabilités dans `asteval`, `diskcache`, `ecdsa` | **ÉCHEC** (paquets non liés au runtime PromptForge) |
| Installation CLI propre | `python -m pip install -e .` dans venv | installation OK ; `pip check` : `No broken requirements found.` | **CONFIRMÉ** |
| CLI `--version` | `promptforge --version` | `PromptForge v0.2.1` | **CONFIRMÉ** |
| CLI `stats` | `promptforge stats` | bibliothèque vide, tableau affiché, code 0 | **CONFIRMÉ** |
| CLI `--help` | `promptforge --help` | aide affichée, code 0 | **CONFIRMÉ** |
| GUI sans PySide6 | `promptforge-gui` | message explicite + code de sortie **2** | **CONFIRMÉ** |
| Suite CLI-only (venv sans `build`) | `python -m pytest -q` | `3 failed, 65 passed, 14 skipped in 21.49s` — 3 échecs `test_packaging_leak` dus à `No module named build` | **ÉCHEC** (dépendance de test absente du venv) |
| `pip-audit` venv CLI | audit du site-packages du venv | vulnérabilités limitées à `pip 25.0.1` ; `rich` sans vulnérabilité signalée ; `promptforge` local ignoré car absent de PyPI | **CONFIRMÉ** (avec réserve outillage) |
| Installation GUI + dev propre | `python -m pip install -e ".[dev,gui]"` dans venv | installation OK ; `pip check` : `No broken requirements found.` | **CONFIRMÉ** |
| Suite complète GUI + dev en venv propre | `QT_QPA_PLATFORM=offscreen python -m pytest -q` | `101 passed, 4 skipped in 47.34s` ; aucune erreur | **CONFIRMÉ** |
| Ruff en venv GUI + dev | `python -m ruff check src tests` | `All checks passed!` | **CONFIRMÉ** |
| `pip-audit` venv GUI + dev | `python -m pip_audit --local --format columns` | 12 constats limités à `pip 25.0.1` (outillage) ; `rich` sans vulnérabilité signalée ; `promptforge` local ignoré car absent de PyPI | **ÉCHEC (outillage pip) / CONFIRMÉ (runtime sans constat)** |

### 7.3 Résultats historiques Phase 3

Les résultats ci-dessous sont **RAPPORTÉS** et n'ont pas été reproduits à l'identique dans cette passe :

- Suite GUI : `101 passed, 4 skipped in 23.96s`.
- Suite CLI-only : `68 passed, 14 skipped in 20.11s`.
- Tests ciblés : `17 passed, 1 skipped in 2.75s`.
- `pip-audit` : `No known vulnerabilities found`.

---

## 8. Qualification Windows et limites

| Contrôle | Statut |
|---|---|
| Démarrage GUI sur écran Windows réel | **NON VÉRIFIÉ** |
| Navigation, sélection, fermeture visuelle | **NON VÉRIFIÉ** |
| Ajout / modification / suppression de prompts sur écran réel | **NON VÉRIFIÉ** |
| Persistance après redémarrage de l'application | **NON VÉRIFIÉ** |
| Installation / désinstallation / mise à jour | **NON VÉRIFIÉ** |
| Conservation des données utilisateur après mise à jour/désinstallation | **NON VÉRIFIÉ** |
| Windows 11 | **NON VÉRIFIÉ** |
| Version minimale `PySide6>=6.6` | **NON VÉRIFIÉ** (seule 6.12.1 est disponible) |
| Installateur natif EXE/MSI/MSIX | **NON QUALIFIÉ** |
| Manifeste WinGet | **NON CRÉÉ / NON SOUMIS** |
| UniGetUI | **NON VÉRIFIÉ** |

---

## 9. Analyse des assets et checksums

### 9.1 Assets publiés sur GitHub — CONFIRMÉ

| Asset | Taille | SHA-256 |
|---|---:|---|
| `promptforge-0.2.1-py3-none-any.whl` | 39 062 octets | `8b6bfb12a76b4099a5cdcf0577e443d2eafd034392a7254180a7c44d675357f2` |
| `promptforge-0.2.1.tar.gz` | 50 412 octets | `dd6941061dc96266e50d6ebf4da64c9705335c7e390c28ff5d77ec79296de46b` |

Release `v0.2.1` : non draft, non prerelease, 2 assets. **CONFIRMÉ** via `gh release view`.

### 9.2 Artefacts locaux historiques — CONFIRMÉ

Les fichiers historiques Phase 3 ont été retrouvés **hors dépôt**, dans le répertoire local d'artefacts `pf-dist-phase3` :

| Artefact | Taille | SHA-256 |
|---|---:|---|
| Wheel local | 41 465 octets | `45CD8554266DBB33A1520EF29C96326FDA792C02BDF0538EE17EB280432A0B6B` |
| Sdist local | 57 751 octets | `7D22A9203B85E8B9058157F07FE00C03234CE6AAF6015860AD28DB85EEBC3881` |

Les tailles et empreintes recalculées correspondent aux valeurs rapportées en Phase 3. **CONFIRMÉ**.

### 9.3 Comparaison et provenance

| Constat | Résultat | Statut |
|---|---|---|
| Wheel GitHub vs source du tag `cabc743` | 12 fichiers `.py` : équivalence sémantique après normalisation CRLF→LF (11 fichiers non vides identiques après normalisation, 1 fichier vide identique) | **CONFIRMÉ** |
| Sdist GitHub vs source du tag `cabc743` | mêmes fichiers `.py` que le wheel, même relation CRLF/LF | **CONFIRMÉ** |
| Wheel local historique vs commits `5d1834` / `4919ce` | 13/13 fichiers `.py` équivalents après normalisation LF ; aucune différence matérielle | **CONFIRMÉ (contenu)** |
| Sdist local historique vs commit `5d1834` | 29/29 fichiers source/test équivalents après normalisation LF | **CONFIRMÉ (contenu)** |
| Différences structurelles | Build local : extra `gui` optionnel + `_gui_app.py` + `gui.py` launcher ; wheel GitHub : PySide6 obligatoire, `gui.py` consolidé | **CONFIRMÉ** |
| Horodatage du build local | `2026-12-02T10:10:18Z`, environ 49 minutes avant le commit `5d1834` | **CONFIRMÉ** |
| Commit exact du build local | contenu compatible avec `5d1834` et `4919ce` ; aucun hash de commit embarqué | **NON VÉRIFIÉ (non unique)** |

Interprétation : le build local `pf-dist-phase3` a probablement été produit depuis le working tree alors non committé qui est devenu `5d1834` (durcissement PR #3), avant que ce commit ne soit créé. Le wheel GitHub, lui, correspond au tag `cabc743` (release `v0.2.1`), avec des fins de ligne CRLF dans l'archive.

**Conclusion** : la divergence est **RÉSOLUE au niveau des artefacts et du contenu source**. Elle s'explique par deux snapshots distincts, et non par une corruption des assets GitHub. Le commit exact du build local reste **NON VÉRIFIÉ** car le contenu est partagé par plusieurs commits. Les assets GitHub restent la référence de la release `v0.2.1` ; aucun asset n'a été remplacé, supprimé ou republié.

---

## 10. État de la distribution

| Canal | État | Statut |
|---|---|---|
| Release GitHub `v0.2.1` | 2 assets publiés, intacts | **CONFIRMÉ** |
| Installation CLI depuis les sources | fonctionnelle en venv propre | **CONFIRMÉ** |
| Installation GUI depuis les sources | dépend de PySide6 ; extra `[gui]` documenté | **CONFIRMÉ** (documentation/commande) |
| Installation depuis les assets GitHub | @@RELEASE_INSTALL@@ | @@RELEASE_INSTALL_STATUS@@ |
| Installateur Windows natif | aucun | **NON QUALIFIÉ** |
| WinGet | aucun manifeste créé/soumis ; `NexaDiag.PromptForgeCommunity` candidat non réservé | **NON SOUMIS** |
| UniGetUI | dépend de WinGet/PyPI | **NON VÉRIFIÉ** |
| PyPI `promptforge` | signalé occupé par un tiers, non revérifié en direct | **RAPPORTÉ / NON REVÉRIFIÉ** |
| PyPI `promptforge-community` | candidat non réservé | **NON RÉSERVÉ** |
| Publication PyPI / WinGet | aucune | **CONFIRMÉ (non effectuée)** |

Aucune publication, aucune soumission de manifeste, aucune création de release ou de tag n'a été effectuée.

**Distinction importante — release publiée vs code source courant** : le wheel de la release `v0.2.1` correspond au tag `cabc743`, antérieur aux durcissements de la PR #3 et à la correction d'installation GUI de la PR #4. Il déclare `PySide6>=6.6` en dépendance **obligatoire** (pas d'extra `gui`). Le code source de `main` (et de cette branche documentaire) utilise au contraire l'extra **optionnel** `[gui]`. Cette distinction est **CONFIRMÉE** par inspection des métadonnées du wheel ; les assets de la release n'ont pas été modifiés.

---

## 11. Contrôle de confidentialité

| Contrôle | Résultat | Statut |
|---|---|---|
| Secrets / clés / mots de passe dans les fichiers suivis | aucun secret détecté | **CONFIRMÉ** |
| Prompts privés ou corpus utilisateur dans le dépôt | aucun ; le package est code-only, la bibliothèque est vide (`.gitkeep`) | **CONFIRMÉ** |
| Données utilisateur dans les archives de distribution | aucune bibliothèque de prompts embarquée | **CONFIRMÉ** (assets GitHub inspectés) |
| Chemins absolus locaux dans la documentation publique | un chemin absolu retiré de `PROMPTFORGE_REMEDIATION_REPORT.md` | **CORRIGÉ** |
| Informations d'autres projets | aucune ajoutée | **CONFIRMÉ** |
| Fichiers applicatifs / tests / CI modifiés | aucun | **CONFIRMÉ** |

---

## 12. État de la CI et de la PR #5

| Élément | Valeur | Statut |
|---|---|---|
| PR #5 | `https://github.com/nexadiag-creator/PromptForge-Community/pull/5` | **OPEN** |
| Fusion | non fusionnée | **CONFIRMÉ** |
| Base | `main` (`6625a4b…`) | **CONFIRMÉ** |
| Head avant ce rapport | `3c23069fa22340dc40b936ae024e7c7f3bedca47` | **CONFIRMÉ** |
| CI sur `3c23069` | 2 checks `SUCCESS` (runs `47077121974`, `47077130751`) | **CONFIRMÉ** |
| CI sur le HEAD final | à vérifier après push du commit portant ce rapport | **EN COURS / À CONFIRMER** |

La PR #5 reste ouverte et non fusionnée. Aucun merge n'a été effectué.

---

## 13. Réserves non résolues

1. **Qualification Windows physique** : non réalisée (écran réel, interaction, persistance, installation/désinstallation/mise à jour). **NON VÉRIFIÉ**.
2. **PySide6 minimum `>=6.6`** : non validé ; seule 6.12.1 est disponible. **NON VÉRIFIÉ**.
3. **Windows 11** : non testé. **NON VÉRIFIÉ**.
4. **Environnement Python global** : PySide6 cassé (DLL), `pip check` et `pip-audit` globaux pollués par des paquets non liés. Les résultats valides sont ceux des environnements virtuels propres. **ÉCHEC environnemental documenté**.
5. **Provenance du build local historique** : divergence **résolue au niveau des artefacts et du contenu source** (build local compatible avec `5d1834`/`4919ce` ; wheel GitHub équivalent au tag `cabc743`). Le commit exact du build local reste **NON VÉRIFIÉ** car plusieurs commits partagent le même contenu. **RÉSERVE**.
6. **Installateur natif Windows / WinGet / UniGetUI** : non qualifiés. **RÉSERVE**.
7. **PyPI** : nom `promptforge` occupé par un tiers (non revérifié en direct) ; aucun nom réservé. **RÉSERVE**.
8. **Installation depuis les assets GitHub** : non rejouée dans cette passe. **NON VÉRIFIÉ**.
9. **Sauvegarde de la régression locale `README.md`** : conservée hors dépôt ; le `README.md` publié est la version corrigée. **CONFIRMÉ**.
10. **Release publiée vs code source courant** : le wheel `v0.2.1` correspond au tag `cabc743` (avant PR #3/#4) et déclare PySide6 obligatoire ; `main` contient les durcissements et l'extra `[gui]` optionnel. Les assets n'ont pas été modifiés. **RÉSERVE de distribution**.

---

## 14. Verdict global

**QUALIFICATION INCOMPLÈTE**

Justification :

- Les contrôles automatisés réellement exécutables ont été exécutés et documentés avec leurs échecs éventuels.
- Ruff, l'installation CLI propre, les commandes CLI, le comportement sans PySide6 et la suite complète en environnement virtuel propre (`101 passed, 4 skipped`) sont **CONFIRMÉS**.
- La CI du dernier commit documentaire connu est **CONFIRMÉE** verte, mais le HEAD final doit repasser la CI après push.
- La qualification Windows physique, la persistance, l'installation/désinstallation/mise à jour, PySide6 minimum, l'installateur natif et WinGet restent **NON VÉRIFIÉS**.
- Les assets et le tag `v0.2.1` sont intacts ; la divergence de provenance est expliquée mais son commit historique exact reste non identifié.

Aucune fusion, aucune publication, aucun nouveau tag, aucune nouvelle release, aucun remplacement d'asset, aucun force-push n'a été effectué.

---

*Fin du rapport final de clôture globale — 2026-12-03.*
