# PromptForge 0.3.0 - Release Notes (pre-release)

## Status (2026-12-07)
- **Pre-release GitHub publiée** (tag `v0.3.0` sur commit `8b11b19`). **Not marked latest/stable.**
- Windows installer: `PromptForge-Setup-0.3.0.exe` (**non signé**, per-user). SHA-256: `CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2`.
- Python assets: `promptforge-0.3.0-py3-none-any.whl`, `promptforge-0.3.0.tar.gz`.
- v0.2.1 reste la version Python wheel/sdist précédente. **Pas de publication PyPI.**

## Installation (Windows)
- Télécharger l'installateur depuis la release v0.3.0.
- Avertissement: installateur **non signé** (SmartScreen possible au téléchargement navigateur).
- Vérifier le SHA-256 avant exécution:
  ```powershell
  Get-FileHash .\PromptForge-Setup-0.3.0.exe -Algorithm SHA256
  # Attendu: CF6256AEDEEF38FFF12869AC53C9BE8D828D9F6F80F468F0DD268C0C7DD84FC2
  ```

## WinGet
- Test local `winget install --manifest` : **OK** (hash vérifié, ARP identique au ProductCode).
- PR microsoft/winget-pkgs **#499099** ouverte, en attente de validation. **NON indexé / pas encore disponible** via `winget install` tant que non fusionnée.

## Limites connues / non testé
- Non testé: avertissement SmartScreen sur téléchargement navigateur, Windows Sandbox.
- Qualification admin/Sandbox non complète.
- La commande `promptforge` n'est **pas ajoutée au PATH** après installation (limite connue, version ultérieure).
- Pas de signature Authenticode. Pas de PyPI.

## Contenu
- Refonte v0.3.0 (core/générateur/bibliothèque/GUI), garde-fous intégrité données, import/export/backup natif JSON.
- Voir aussi `RELEASE_NOTES_0.3.0rc1.md` et `CHANGELOG.md`.
