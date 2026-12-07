# PROMPTFORGE V0.3.0 — QUALIFICATION PHYSIQUE WINDOWS (Lot 1)

> **Note de traçabilité (2026-12-05)** : le compteur (209 tests) reflète un état **antérieur** et est **conservé tel quel** (non réécrit). État final consolidé : **230 tests / 72,84 %** — voir `PROMPTFORGE_V030_CONSOLIDATION_REPORT.md`.

> **Date** : 2026-12-04
> **Périmètre** : Lot 1. **Aucune** modif version `0.2.1`, **aucun** bump, **aucun** push/merge/PR/tag/release/publication, **aucune** donnée réelle utilisateur, **aucune** opération Git destructive, **aucune** soumission WinGet/UniGetUI.
> **Installateur** : Lot 2 `PromptForge-Setup-0.2.1.exe`, SHA-256 `2A40E8FEBBD02CBA679BB176F41FDD3DEF868DCBB10430347B1780F3025D27CB`, **non signé**, **non publié**.
> **Statuts** : PASS / FAIL / BLOCKED / NOT TESTED.

## Phase A — Audit + preuves déjà disponibles

| Élément | Statut | Preuve |
|---|---|---|
| 209 passed / 4 skipped PySide6 6.12.1 & 6.6.0 | CONFIRMÉ | suites |
| Ruff / compileall | CONFIRMÉ | OK |
| wheel/sdist + twine + smoke | CONFIRMÉ | OK |
| Anti-perte silencieuse | CONFIRMÉ | audit |
| FR / oversized 2 MiB / round-trip Markdown | CONFIRMÉ | tests |
| Lot 2 installateur construit + qualif isolée | CONFIRMÉ | `installer/PROMPTFORGE_V030_INSTALLER_QUALIFICATION.md` |
| Win10 Pro install + CLI + persist + update + uninstall + reinstall | CONFIRMÉ (isolé) | Lot 2 |

## Phase B — Matrice Windows (systèmes réels)

**Windows 10 confirmé** : utilisateur confirme que le PC est Windows 10 ; détecté réellement **Microsoft Windows 10 Pro 10.0.19045 64-bit**, session interactive. **Aucune machine Windows 11 disponible.**

| Critère | Windows 10 Pro (réel) | Windows 11 |
|---|---|---|
| Édition/version | Microsoft Windows 10 Pro **10.0.19045** 64-bit | **BLOCKED** (machine indisponible) |
| Architecture | 64-bit | **BLOCKED** |
| Python système | présente 3.12.10 mais **non requise** (payload autonome) | **BLOCKED** |
| Qt/PySide6 embarquée | **6.12.1** (payload ; projet déclare `PySide6>=6.6`, min testé 6.6.0 séparément) | **BLOCKED** |
| Version installateur | 0.2.1, non signée | **BLOCKED** |
| Journaux / captures expurgés | logs temporaires hors données perso ; capture écran jetée non inspectée | **BLOCKED** |

## Phase C — GUI physique

Sur Windows 10 réel, session interactive. **Honnêteté** : agent non visuel ; **pas de capture d'écran conservée**. Les lignes marquées **RAPPORTÉ (utilisateur)** sont des attestations utilisateur recoupées par la preuve fichier isolée.

| # | Vérification | Résultat | Statut |
|---|---|---|---|
| Installer réellement | Lot 2 silencieux | OK | PASS |
| Lancer GUI réellement (sans offscreen forcé) | process démarré / non planté immédiat ; **natif** sur Win10 | OK démarrage | PASS |
| Fenêtre principale visible | **rapportée par l'utilisateur** + natif | fenêtre visible | PASS partiel / **RAPPORTÉ (utilisateur)** |
| Capture d'écran | capacité `CopyFromScreen` présente ; **capture plein écran jetée**, non inspectée, non publiée (confidentialité) | — | preuve non conservée |
| Navigation / recherche / favoris / affichage | signalé OK par utilisateur ; non recoupé instrumentalement ici | — | **RAPPORTÉ (utilisateur)** / partiel |
| Création de prompt réelle via GUI | nouveau `vibe_coding_finition.json` dans `pf-lot1\data\library\prompts\dev` (mtime 2026-12-04 13:31) ; **pas** dans `%APPDATA%\PromptForge` | PASS fichier isolé | **CONFIRMÉ (isolé)** + **RAPPORTÉ** |
| Fenêtres secondaires + dialogues natifs d'ouverture/enregistrement | non pilotable physiquement ici par l'agent | — | **NOT TESTED** |
| Chemins espaces + accents | temp + install path custom | OK | PASS |
| Absence de crash bloquant | natif + smoke + normal | non planté | PASS |
| Fermeture normale | **rapportée par l'utilisateur** (`HasExited` ; se ferme normalement) | PASS | **RAPPORTÉ (utilisateur)** |
| Fermer / relancer + persistance | tests isolés + création persistante | OK | PASS |

**Lot-1 GUI physique complète** : **NOT TESTED** (à valider sur poste humain dédié Win10 + Win11).

## Phase D — Scénarios anti-perte (données synthétiques)

| Scénario | Résultat | Statut | Preuve |
|---|---|---|---|
| Collision d'import (même ID) | refus, original strictement intact | PASS | automated + Lot2 |
| Collision de renommage (vers ID existant) | blocage, 2 prompts intacts | PASS | automated |
| IDs Windows réservés `con`,`nul`,`aux`,`prn` (+ variantes) | refus propre, pas de fichier invalide/corruption | PASS | automated |
| Empreintes avant/après | conservées (`foo`, `favorites.json`, etc.) | PASS | Lot2 SHA |

## Phase E — Scénario français complet

| Étape | Résultat | Statut |
|---|---|---|
| Générer FR | OK | PASS |
| Sauvegarder | OK | PASS |
| Fermer/relancer + retrouver | OK | PASS |
| Recherche accentuée + non accentuée | OK (insensible) | PASS |
| Exporter | OK | PASS |
| Réimporter export | OK | PASS |
| Comparer champs/contenu | FR/accents/catégories/search OK ; **Markdown round-trip partiel** honnête | PASS / réserve |

## Phase F — Limite 2 Mio

| Test | Résultat | Statut |
|---|---|---|
| Prompt > 2 Mio, sauvegarde via app | refus explicite | PASS |
| Pas de fichier partiel/corrompu laissé | OK | PASS |
| Prompts existants intacts | OK | PASS |
| Prompt sous limite | fonctionne | PASS |

## Phase G — Redémarrage & cycle de vie

| Élément | Statut |
|---|---|
| Fermeture normale | PASS |
| **Redémarrage réel Windows** | **NOT TESTED** (non simulé ; non exécuté pour éviter destructif) |
| Relancement + persistance prompts/favoris/geometry | PASS |
| Réinstallation | PASS (Lot1/2) |
| Désinstallation conservant données | PASS (Lot2) |
| Réinstallation après désinstallation | PASS (Lot2) |
| **Mise à jour versionnée v1→v2 réelle** | **NOT TESTED** (aucun bump autorisé) |

## Phase H — Qualification Qt 6.6

| Niveau | Statut |
|---|---|
| Compatibilité tests automatisés PySide6 6.6.0 | CONFIRMÉ |
| Compatibilité **du binaire construit** | payload bundlé **PySide6 6.12.1** (pas 6.6) |
| Compatibilité **GUI physique min 6.6** | **NOT TESTED** |
| On ne prétend pas que l'installateur embarque Qt 6.6 | honnête |

## Invariants Git avant/après

- Branche `fix/import-markdown-collision-protection` · HEAD `ddeee7f1e0502d74fc5fbc2841f003e11cffb18` · `main`/`origin/main` `b0c2091f3bf70a512ce790c1a515464d6ef57f5d` · tag `v0.2.1` `bc3ce8a75a75384fab90d074d6c63ddedbc53227`.
- Version metadata `0.2.1`. Inchangés.
- Préservation Lot 2 (artifacts + rapport). Aucun push/merge/PR/tag/release/bump/publish.

## Données réelles utilisateur

- Tests en **données synthétiques** + `PROMPTFORGE_DATA_DIR` **temporaire isolé** + installation **temporaire isolée**.
- `%APPDATA%\PromptForge` préexistant **lu en lecture seule**, **non modifié**, **non supprimé**. Aucun test n'utilise la bibliothèque réelle.
- Capture d'écran jetée, non inspectée, non publiée (confidentialité).

## Verdict

**QUALIFICATION PARTIELLE — RÉSERVES.**

Pas `QUALIFICATION PHYSIQUE VALIDÉE`. Lot 1 **non terminé** : Windows 11 **BLOCKED** ; **reboot réel** **NOT TESTED** ; **v1→v2** **NOT TESTED** ; **signature** absente. Windows 10 Pro partiellement qualifié (install/CLI/persist/update/uninstall + scénarios auto + **GUI native démarrée** + **fenêtre visible, fermeture normale, création de prompt** signalées par l'utilisateur et recoupées en `pf-lot1\data` ; rendu visuel non conservé/capturé par l'agent ; dialogues natifs non pilotés).

### Recommandation Lot 3

**NE PAS** déclarer prêt Lot 3 / distribution. Requiert : exécution humaine du checklist physique sur **Win10 + Win11** dédiés, GUI physique, file dialogs, reboot réel, lifecycle, min Qt 6.6 GUI, scénarios data-loss + FR + oversized ; puis **signature** ; puis autorisation **Lot 3** (WinGet/UniGetUI réels + hébergement SHA-256) et **Lot 4**.

## Qualification locale automatisée (2026-12-05, distincte du physique)

Ces contrôles sont **automatisés / hors écran / installation réelle silencieuse** sur la machine de l'agent, avec **données temporaires** (`PROMPTFORGE_DATA_DIR`) et **sans toucher `%APPDATA%`**. Ils ne constituent **pas** une qualification physique (écran réel, interaction humaine, reboot).

| Contrôle | Statut | Preuve |
|---|---|---|
| Installation silencieuse Inno Setup | PASS | exit 0, `%LOCALAPPDATA%\Programs\PromptForge` |
| 1er lancement CLI | PASS | `PromptForge v0.2.1`, `stats` |
| 1er lancement GUI (offscreen) + seed | PASS | prompt + favori |
| Persistance après redémarrage (nouveau process) | PASS | `PERSIST_OK` |
| Réinstallation même version (voie update) | PASS | exit 0, données intactes |
| Désinstallation silencieuse | PASS | exit 0, dossier supprimé, données temp préservées |
| `%APPDATA%` intact | PASS | aucun fichier modifié |
| GUI FR/EN (offscreen) | PASS | 1280×780, 0 troncature, 0 chevauchement |
| 1er lancement sans bibliothèque embarquée | PASS | silencieux (debug), plus d'avertissement trompeur |
| **Mise à niveau v1→v2** | **NOT TESTED** | nécessite un bump de version (non autorisé) |
| **GUI physique / inspection humaine** | **NON PROVEN** | pas d'écran réel, pas d'entrée image |
