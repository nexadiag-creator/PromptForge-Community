# PROMPTFORGE V0.3.0 — INSTALLER QUALIFICATION (Lot 2 — construction réelle + qualification isolée)

> **Date** : 2026-12-04
> **Périmètre** : Lot 2 uniquement. **Aucun** bump de version, **aucune** publication, **aucune** modif Git (main/tag/branche), **aucune** soumission WinGet/UniGetUI, **aucune** suppression données utilisateur.
> **Statut** : installateur natif **construit** et **qualifié en isolation**. PAS signé. PAS publié. Lot 1 (Win10/11 physique complet) distinct et NON achevé.

## 1. Versions des outils

| Outil | Version |
|---|---|
| OS test | Microsoft Windows 10 Pro 10.0.19045 64-bit |
| Python (build + runtime payload) | 3.12.10 (PyInstaller embarqué; **pas de Python système requis à l’exécution**) |
| Inno Setup Compiler | **6.7.3** (JRSoftware.InnoSetup; `ISCC.exe`, installé hors dépôt) |
| PyInstaller | 6.22.3 |
| PySide6 (GUI) | 6.12.1 (bundlé; projet déclare `PySide6>=6.6`, min testé séparément) |
| rich | 15.0.0 |
| promptforge version metadata | **0.2.1** (inchangée) |

## 2. Architecture retenue

- **Installateur natif Inno Setup 6** (`installer/PromptForge.iss`).
- **Payload autonome PyInstaller onedir** → installateur n’exige **aucun Python système**.
  - `{app}\promptforge\promptforge.exe` (CLI, console)
  - `{app}\promptforge-gui\promptforge-gui.exe` (GUI, windowed)
- Installation **per-user** (`PrivilegesRequired=lowest`, `{localappdata}\Programs\PromptForge`), `MinVersion=10.0`.
- **Données préservées** : `%APPDATA%\PromptForge` (défaut) ou `PROMPTFORGE_DATA_DIR` ; `library\`, `favorites.json`, `geometry.json`, `backups\`. `[UninstallDelete]` supprime `{app}` only.
- Raccourcis StartMenu CLI + GUI.

## 3. Étapes de construction

1. Capture état Git avant (branche/HEAD/main/tag/version).
2. `python -m PyInstaller` onedir CLI (`--console`, name=promptforge).
3. `python -m PyInstaller` onedir GUI (`--windowed`, name=promptforge-gui, hidden `promptforge._gui_app`).
4. Stage payload (`stage\promptforge`, `stage\promptforge-gui`).
5. `ISCC /DAppVersion=0.2.1 /DStageDir=<stage> /DOutputDir=<out> installer/PromptForge.iss`.
6. Vérif anti-fuite : **aucun** `assets/library/prompts/**.json` packagé.
7. SHA-256 + taille émis. Répertoire de sortie **isolé hors dépôt**.
8. Capture état Git après (inchangé).

Reproductible via `installer/build.ps1`. **Aucune** écriture dans le dépôt. **Aucune** version modifiée. **Aucun** signataire.

## 4. Artefacts générés

| Artefact | Chemin (isolé, hors dépôt) |
|---|---|
| Installateur | `C:\Users\user\AppData\Local\Temp\opencode\pf-v030-installer\out\PromptForge-Setup-0.2.1.exe` |
| Payload CLI | `...\stage\promptforge\promptforge.exe` |
| Payload GUI | `...\stage\promptforge-gui\promptforge-gui.exe` |

- **Taille installateur** : 79 406 790 octets
- **SHA-256 installateur** : `2A40E8FEBBD02CBA679BB176F41FDD3DEF868DCBB10430347B1780F3025D27CB`

(Le SHA du payload `promptforge.exe` autonome installé : `promptforge.exe --version` → `PromptForge v0.2.1`.)

## 5. Tests réalisés et résultats

| # | Scénario (Phase C/D) | Résultat | Statut |
|---|---|---|---|
| 1 | Installation propre silencieuse (`/VERYSILENT /CURRENTUSER /DIR=...`) | OK | PASS |
| 2 | Lancement GUI exe présent | OK | PASS |
| 3 | CLI `promptforge.exe --version` → `PromptForge v0.2.1`, sans Python système | OK | PASS |
| 4 | `promptforge list` lit prompts + favoris sous `PROMPTFORGE_DATA_DIR` | OK (1 prompt listé) | PASS |
| 5 | Création prompt `foo` + `favorites.json`, SHA capturés | OK | PASS |
| 6 | Réinstallation par-dessus (update) silencieuse | OK | PASS |
| 7 | Données `foo` + `favorites.json` **inchangées** après update (SHA match) | OK | PASS |
| 8 | CLI toujours `0.2.1` après update | OK | PASS |
| 9 | Smoke GUI offscreen (`QT_QPA_PLATFORM=offscreen`) | process démarré, non planté immédiat, tué | PASS (offscreen) / NOT TESTED physique |
| 10 | Désinstallation silencieuse (`unins000.exe /VERYSILENT`) | app supprimée | PASS |
| 11 | Données `foo` **préservées** après désinstallation (SHA match) | OK | PASS |
| 12 | Réinstallation après désinstallation | OK `0.2.1`, données encore là | PASS |
| 13 | Chemins avec espaces/accents (temp path `opencode`, DIR custom) | OK | PASS |
| 14 | Aucune donnée perso stockée dans répertoire applicatif | `PROMPTFORGE_DATA_DIR` externe, `%APPDATA%` | PASS |
| 15 | Anti-fuite prompts privés | aucun `assets/library/prompts` packagé | PASS |
| 16 | Installation sans Python système préinstallé | PyInstaller autonome | PASS |

## 6. Défauts rencontrés et corrections

- **Résolution `iscc`** : pas dans PATH → appel par chemin complet `C:\Users\user\AppData\Local\Programs\Inno Setup 6\ISCC.exe` ; `build.ps1` auto-résout. CORRIGÉ.
- **`rich.__version__`** absent → `importlib.metadata.version`. (informatif seulement). CORRIGÉ.
- **Avertissement bénin** `Library directory not found ... assets\library, falling back` : `_find_library_dir` ne trouve pas la lib bundlée dans PyInstaller ; **n’affecte pas** le fonctionnement (lib code-only vide + bibliothèque utilisateur). RÉSERVE documentée.
- **Encodage `PromptForge •`** rendu `�` dans la capture PowerShell (UTF-8) ; **non** défaut applicatif. RÉSERVE.
- **Renommage/remplacement d’existant** : N/A (pas de modif fichiers existants).

## 7. Risques résiduels

- **Physique** : testé sur **Windows 10 Pro** réel mais **pas** dans un lab Windows disposable dédié ; **Windows 11** non testé ; Lot 1 incomplet.
- **PySide6 min 6.6** : payload bundlé avec **6.12.1** ; min **6.6** validé pour tests, **pas** pour l’installateur empaqueté.
- **Signature** : **non signé** → SmartScreen/antivirus possibles.
- **Mise à jour versionnée** : réinstallation par-dessus **même version** testée ; pas de build v1→v2 réel (aucun bump autorisé).
- **Reproductibilité binaire bit-pour-bit** : build reproductible (même env), pas garantie bit-pour-bit.
- **Concurrence inter-process** : verrou advisory, pas atomicité distribuée.
- **Markdown** : pas round-trip total (native JSON recommandé).
- **GUI import** : présent (Data ▸ Import, Markdown + JSON natif), testé hors écran ; non qualifié physiquement.

## 8. Statut de signature

**NON SIGNÉ.** Aucun certificat numérique ; aucune signature artificielle. `SignTool` non configuré. Réserve documentée pour distribution large.

## 9. Compatibilité Windows démontrée

- **Windows 10 Pro 10.0.19045 64-bit** : installation per-user, CLI, GUI offscreen, persistance, update, désinstall, réinstall — **PASS**.
- **Windows 11** : **NOT TESTED** (Lot 1).
- **GUI physique réelle** : **NOT TESTED** (offscreen seulement; Lot 1).
- Sans Python système : **PASS**.

## 10. Conditions restantes avant distribution

1. **Lot 1** qualification physique Windows 10 **et** Windows 11 (lab disposable), GUI physique, file dialogs, reboot/persistance, lifecycle, min Qt 6.6 GUI physique, 3 scénarios data-loss, FR, oversized.
2. **Signature numérique** si distribution large (SmartScreen).
3. **Lot 3** distribution réelle : hébergement, SHA-256 vérifiable, **puis** manifeste WinGet conforme + UniGetUI.
4. **Lot 4** : autorisation explicite → bump 0.3.0 → tests finaux → PR/revue → publication.

## Verdict Lot 2

**INSTALLATEUR CONSTRUIT + QUALIFICATION ISOLÉE PASS — non signé, non publié, non bumpé.**
**PAS** distribution finale. **PAS** WinGet/UniGetUI. **PAS** publication.
