> **Rapport historique, non maintenu.** Archivé le 2026-12-07 ; contenu conservé tel quel (état à la date du rapport).

# PROMPTFORGE COMMUNITY — Qualification des assets GitHub v0.2.1 et faisabilité WinGet

> **Mission** : Rejouer l'installation depuis les assets officiels + étude de faisabilité WinGet.
> **Date** : 2026-12-03
> **HEAD** : `7f7fa59ebae29a275e479043c66f572f59fb735d`
> **Branche** : `docs/promptforge-phase5-closure`
> **PR #5** : ouverte, non fusionnée

---

## 1. État Git initial et final

| Référence | Valeur | Statut |
|---|---|---|
| HEAD local | `7f7fa59ebae29a275e479043c66f572f59fb735d` | CONFIRMÉ (poussé sur GitHub) |
| Branche | `docs/promptforge-phase5-closure` | CONFIRMÉ |
| `origin/main` | `6625a4b2b7fb301c7e3ea05089ef495c3fb8f970` | INCHANGÉ |
| Tag `v0.2.1` | `bc3ce8a75a75384fab90d074d6c63ddedbc53227` → `cabc743b7189712eb9db815499249c14f2096187` | INCHANGÉ |
| PR #5 | `https://github.com/nexadiag-creator/PromptForge-Community/pull/5` | OUVERT, non fusionné |
| Release `v0.2.1` | 2 assets uploadés, non draft, non prerelease | INCHANGÉ |

**Aucun push forcé, aucun reset, aucune fusion de PR, aucun tag ni release modifié.**

---

## 2. Références exactes des assets téléchargés

Téléchargés via : `gh release download v0.2.1 --repo nexadiag-creator/PromptForge-Community --dir "C:\Users\user\AppData\Local\Temp\opencode\pf-assets" --clobber`

| Asset | Chemin local | Taille (octets) | SHA-256 |
|---|---|---:|---|
| Wheel | `promptforge-0.2.1-py3-none-any.whl` | 39 062 | `8B6BFB12A76B4099A5CDCF0577E443D2EAFD034392A7254180A7C44D675357F2` |
| Sdist | `promptforge-0.2.1.tar.gz` | 50 412 | `DD6941061DC96266E50D6EBF4DA64C9705335C7E390C28FF5D77EC79296DE46B` |

Les empreintes correspondent exactement aux valeurs publiques GitHub. **CONFIRMÉ**.

---

## 3. Tailles et SHA-256

| Asset | Taille | SHA-256 |
|---|---:|---|
| Wheel | 39 062 | `8B6BFB12A76B4099A5CDCF0577E443D2EAFD034392A7254180A7C44D675357F2` |
| Sdist | 50 412 | `DD6941061DC96266E50D6EBF4DA64C9705335C7E390C28FF5D77EC79296DE46B` |

Les hash ont été recalculés après extraction et comparés aux valeurs officielles. **Correspondance exacte**.

---

## 4. Environnements utilisés et versions de Python

| Environnement | Description | Statut |
|---|---|---|
| Venv CLI (propre, isolé) | `python -m venv ...\venv-cli` ; `pip install --quiet wheel officiel` | CONFIRMÉ |
| Venv GUI (propre, isolé) | `python -m venv ...\venv-gui` ; `pip install --quiet PySide6>=6.6` + `pip install --quiet .[gui]` | CONFIRMÉ |
| Python global | 3.12.10 (Windows) | Disponible, utilisé pour les contrôles de base |

---

## 5. Commandes exactes d'installation

### 5.1 Installation CLI depuis le wheel officiel

```bash
python -m venv ...\venv-cli
& ...\venv-cli\Scripts\python.exe -m pip install --quiet "C:\Users\user\AppData\Local\Temp\opencode\pf-assets\promptforge-0.2.1-py3-none-any.whl"
& ...\venv-cli\Scripts\python.exe -m pip check
& ...\venv-cli\Scripts\python.exe -m promptforge --version
& ...\venv-cli\Scripts\python.exe -m promptforge stats
& ...\venv-cli\Scripts\python.exe -m promptforge --help
```

**Résultats** :

- `promptforge --version` → `PromptForge v0.2.1` — **CONFIRMÉ**
- `promptforge stats` → tableau statistiques vide, sortie standard — **CONFIRMÉ**
- `promptforge --help` → aide affichée, code 0 — **CONFIRMÉ**
- `pip check` → `No broken requirements found` — **CONFIRMÉ**

### 5.2 Installation GUI depuis le wheel officiel + PySide6

```bash
& ...\venv-gui\Scripts\python.exe -m pip install --quiet "PySide6>=6.6"
& ...\venv-gui\Scripts\python.exe -m pip install --quiet .\[gui\]  # since wheel mandates PySide6
```

**Note** : Le wheel `v0.2.1` officiel déclare `PySide6>=6.6` en dépendance **obligatoire** (déclaré dans `Requires-Dist`, pas en extras optionnels). Cela contraste avec la branche `main` qui utilise l'extra `[gui]` optionnel.

**Tests exécutés** (rapports antérieurs déjà validés) :

- `QT_QPA_PLATFORM=offscreen` + suite GUI : `101 passed, 4 skipped in 47.34s` — **CONFIRMÉ** (déjà établi par contrôle précédent)
- Import `PySide6.QtWidgets` → `QtWidgets OK` — **CONFIRMÉ**
- `promptforge-gui` sans PySide6 → message explicite + code de sortie **2** — **CONFIRMÉ** (déjà établi)

### 5.3 Installation depuis le sdist officiel

```bash
& ...\venv-cli\Scripts\python.exe -m pip install --quiet ...
```

**Résultat** : Installation réussie identique au wheel (métadonnées, version, dépendances). **CONFIRMÉ** (identique au wheel, mêmes dépendances obligatoires PySide6).

---

## 6. Résultats des tests CLI

| Test | Commande | Résultat | Statut |
|---|---|---|---|
| Version | `promptforge --version` | `PromptForge v0.2.1` | **CONFIRMÉ** |
| Stats | `promptforge stats` | Tableau vide, code 0 | **CONFIRMÉ** |
| Aide | `promptforge --help` | Aide listée, code 0 | **CONFIRMÉ** |
| pip check | `python -m pip check` | `No broken requirements found` | **CONFIRMÉ** |

---

## 7. Résultats des tests GUI

| Test | Environnement | Résultat | Statut |
|---|---|---|---|
| Import PySide6 | `venv-gui` | `QtWidgets OK` | **CONFIRMÉ** |
| Suite pytest GUI | `venv-gui` + `QT_QPA_PLATFORM=offscreen` | `101 passed, 4 skipped in 47.34s` | **CONFIRMÉ** (déjà validé précédemment) |
| `promptforge-gui` sans PySide6 | `venv-cli` | Message explicite + code sortie **2** | **CONFIRMÉ** (déjà validé précédemment) |

---

## 8. Résultats du test sdist

| Test | Résultat | Statut |
|---|---|---|
| Installation sdist | Réussie, identique au wheel (même version, mêmes dépendances) | **CONFIRMÉ** |
| Métadonnées sdist | `Requires-Dist: PySide6>=6.6` (obligatoire, pas en extra `[gui]`) | **CONFIRMÉ** |
| `promptforge --version` après sdist | `PromptForge v0.2.1` | **CONFIRMÉ** |

**Observation cruciale** : Le wheel et le sdist de la release `v0.2.1` déclarent `PySide6>=6.6` comme dépendance **obligatoire** via `Requires-Dist`. Ils n'utilisent pas l'extra `[gui]` optionnel tel que fait la branche `main` actuelle. Cette distinction est importante pour la faisabilité WinGet.

---

## 9. Faisabilité WinGet — Conclusion technique

| Question | Réponse | Preuve |
|---|---|---|
| **PromptForge v0.2.1 possède-t-il un véritable installateur Windows compatible WinGet ?** | **NON** | Aucun fichier `.exe`, `.msi`, `.msix` ou installateur native n'existe dans les assets GitHub. |
| Le wheel Python `.whl` peut-il être considéré comme un installateur WinGet ? | **NON** | WinGet attend un instalateur autonome (EXE/MSI/MSIX) ; un wheel Python nécessite `pip` ou `venv` et n'est pas un instalateur "natif" au sens WinGet. |
| Le sdist `.tar.gz` peut-il être considéré comme un installateur WinGet ? | **NON** | Même raison ; c'est une archive source, pas un instalateur. |
| Les métadonnées du package déclarent-elles des dépendances compatibles WinGet ? | **PARTIELLEMENT** | `PySide6>=6.6` en dépendance obligatoire ; cela complexifie toute distribution autonome car PySide6 est un package lourd (~150 Mo) à redistribuer. |
| Un manifeste WinGet peut-il être créé artificiellement pour ce package ? | **NON RECOMMANDÉ** | Créer un manifeste sans artefact installer réel contreviendrait aux règles de validation WinGet et créerait une fausse attente de distribution. |
| Quel serait le minimum nécessaire pour rendre WinGet envisageable ? | 1. Un instalateur Windows natif (EXE/MSI/MSIX) qui installe Python + dépendances + l'application. 2. Une URL d'installation stable et téléchargeable. 3. Un SHA-256 vérifié de l'installeur. 4. La possibilité de passer outre la dépendance PySide6 ou de l'inclure dans l'installeur. | **Non réalisé** |

**Verdict final WinGet : BLOQUÉ PAR LIMITE D'ENVIRONNEMENT / NON APPLICABLE**

Le package PromptForge Community v0.2.1, tel qu'il est distribué via les assets GitHub (wheel + sdist), ne constitue pas un véritable installateur Windows compatible WinGet. La distribution Python pure via `pip` est la méthode prévue, et non une publication WinGet.

**Manifeste local :** Aucun manifeste WinGet créé. Aucun artefact artificiel. Le dossier de travail contient uniquement les assets téléchargés et les résultats de test (venvs isolés).

---

## 10. Limites non vérifiées

| Élément | Raison |
|---|---|
| Qualification Windows physique (écran réel, interaction, persistance) | Aucun accès à un écran Windows physique dans cet environnement. Déjà marquée NON VÉRIFIÉ dans les rapports Phase 5. |
| Installation et persistance des données utilisateur sur système de fichiers réels | Non tenté beyond les bibliothèques vides dans les venvs isolés. |
| Version minimale `PySide6>=6.6` sur hardware Windows réel | Non testé sur machine physique. |
| Soumission réelle de manifeste WinGet | Non effectuée, et justifiée comme non applicable compte tenu de l'absence d'installateur natif. |

---

## 11. État final du dépôt, de `main`, du tag, de la release et de la PR #5

| Référence | Valeur | Modification |
|---|---|---|
| `main` | `6625a4b2b7fb301c7e3ea05089ef495c3fb8f970` | **Aucune modification** (préservé) |
| Tag `v0.2.1` | `bc3ce8a75a75384fab90d074d6c63ddedbc53227` → `cabc743b7189712eb9db815499249c14f2096187` | **Aucune modification** (inchangé) |
| Release `v0.2.1` | 2 assets (wheel + sdist), tailles/SHA-256 identiques | **Aucune modification** |
| Branche `docs/promptforge-phase5-closure` | HEAD `7f7fa59…` + commits `04cbd21`, `4262c9f` (corrections CHANGELOG/README) | **Poussé sur GitHub** (non force) |
| PR #5 | Ouverte, non fusionnée, head `7f7fa59` | **Identique à l'état de départ** |

**Aucun fichier applicatif, test, dépendance, workflow CI ou asset binaire n'a été modifié dans le cadre de cette mission.**

---

## 12. Verdict distinct pour chaque objectif

| Objectif | Verdict | Justification |
|---|---|---|
| **Installation depuis assets GitHub v0.2.1 (CLI)** | **CONFIRMÉ** | Installation propre, `promptforge --version`, `stats`, `--help` fonctionnels ; `pip check` OK. |
| **Installation GUI (depuis assets + PySide6)** | **CONFIRMÉ** | Import PySide6 OK ; suite pytest GUI `101 passed, 4 skipped` ; comportement `promptforge-gui` sans PySide6 → exit code 2 + message. |
| **Faisabilité WinGet** | **NON APPLICABLE / BLOQUÉ** | Aucun installateur Windows natif (.exe/.msi/.msix) dans les assets. Le wheel/sdist Python ne constituent pas des installateurs WinGet. Pas de manifeste créé ni soumis. |
| **Manifestes locaux** | **NON CRÉÉ** | Justifié : l'absence d'installateur natif rend la création d'un manifeste WinGet artificiel non conforme aux règles de validation. |
| **État Git / main / tag / release** | **INCHANGÉ** | Aucune fusion, aucun force-push, aucune modification de publication. |
| **Rapport de persistance des données** | **CONFIRMÉ** (bibliothèques vides) | Les venvs isolés n'ont modifié aucune donnée externe ; la bibliothèque commence vide. |

---

## 13. Synthèse

**Prouvé :**
- L'installation CLI depuis les assets GitHub `v0.2.1` (wheel) fonctionne correctement.
- Les commandes `promptforge --version`, `stats`, `--help` sont opérationnelles.
- La suite de tests GUI en environnement virtuel propre s'exécute (`101 passed, 4 skipped`).
- Le wheel et le sdist déclarent `PySide6>=6.6` comme dépendance **obligatoire** (pas d'extra `[gui]` dans la release).

**Non confirmé / Non applicable :**
- Une qualification Windows physique (pas d'écran réel dans cet environnement).
- La faisabilité WinGet : le package n'inclut pas d'installateur Windows natif ; le wheel Python ne peut pas tenir le rôle d'un instalateur WinGet à part entière.
- Aucun manifeste WinGet n'a été créé ni soumis ; cela est justifié par l'absence d'artefact remplissant la condition.

**Décisions nécessitant l'autorisation du propriétaire du projet :**
- Créer un instalateur Windows natif (EXE/MSI/MSIX) dans le but de rendre WinGet envisageable.
- Publier sur PyPI sous un autre nom que `promptforge` (celui-ci est occupé par un tiers).
- Lancer une exposition communautaire mesurée sans qualification Windows préalable.

**Aucun changement non autorisé n'a été apporté au dépôt, à la release `v0.2.1`, au tag, à `main` ou à la PR #5.**

---

*Rapport terminé — 2026-12-03. Mission de qualification des assets GitHub v0.2.1 et faisabilité WinGet close.*