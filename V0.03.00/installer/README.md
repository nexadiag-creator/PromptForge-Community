# PromptForge — Installer / Distribution (Lot 2 — CONSTRUCTION RÉELLE ISOLÉE)

> **Statut** : installateur natif **construit et qualifié en isolation**.
> **Pas** publié. Version metadata reste `0.2.1`. **Pas** de bump.
> **Pas** de signature numérique (aucun certificat).
> **Pas** de manifeste WinGet/UniGetUI soumis.
> Lot 1 (qualification physique Win10/11 complète) reste distinct et non achevé.
>
> Rapport : `PROMPTFORGE_V030_INSTALLER_QUALIFICATION.md`.
> Étude : `../PROMPTFORGE_V030_FINALIZATION_AUDIT.md`.

## Architecture retenue

- **Installateur natif Inno Setup 6** (`PromptForge.iss`).
- **Payload autonome PyInstaller onedir** (Python embarqué, **sans Python système**).
  - `promptforge\promptforge.exe` (CLI, console)
  - `promptforge-gui\promptforge-gui.exe` (GUI, windowed, PySide6>=6.6)
- Installation **per-user** (`PrivilegesRequired=lowest`, `{localappdata}\Programs\PromptForge`).
- **Données préservées** : `%APPDATA%\PromptForge` / `PROMPTFORGE_DATA_DIR` ; `library\`, `favorites.json`, `geometry.json`, `backups\` **jamais** supprimés sur update/désinstall.
- Désinstallation sûre (app files only).

## Fichiers

- `PromptForge.iss` — script Inno Setup.
- `build.ps1` — build reproductible isolé (PyInstaller + ISCC + SHA-256 + anti-fuite). **Ne modifie aucune version**, **ne publie rien**.
- `PROMPTFORGE_V030_INSTALLER_QUALIFICATION.md` — rapport de qualification.

## Build réel

```powershell
./build.ps1 -Python python -InnoCompiler '<...>\ISCC.exe'
```

Sortie isolée (temp), **hors dépôt**. SHA-256 émis.

## Non fait (explicite)

- Aucune version modifiée (0.2.1).
- Aucune publication (GitHub/PyPI/WinGet/UniGetUI).
- Aucune signature numérique.
- Aucune suppression de données utilisateur.
