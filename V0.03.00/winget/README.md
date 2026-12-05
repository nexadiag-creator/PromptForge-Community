# PromptForge — winget / UniGetUI distribution

## État
- Installateur natif Inno Setup : `installer/PromptForge.iss` (build via `installer/build.ps1`).
- Manifests winget : ce dossier (3 fichiers, schéma 1.9.0).
- **Non publié** : aucun manifeste soumis, aucun asset hébergé, aucune version bumpée.

## Prérequis avant soumission publique
1. Héberger `PromptForge-Setup-<version>.exe` sur une release GitHub **stable** (URL publique).
2. Recalculer le SHA-256 de l'asset hébergé et mettre à jour `InstallerSha256`.
3. Remplacer `OWNER/REPO` et la version dans les 3 fichiers.
4. (Recommandé) Signer l'installateur (certificat code signing) pour éviter SmartScreen.
5. Qualifier physiquement Windows 10/11 (install → update → uninstall, reboot, persistance).

## Soumission
- `wingetcreate new NexaDiag.PromptForgeCommunity.<version>` puis PR vers `microsoft/winget-pkgs`.
- Après merge : `winget install NexaDiag.PromptForgeCommunity` et `winget upgrade` fonctionnent.
- UniGetUI voit automatiquement les packages winget.

## Test local (Option A)
`winget install --manifest <manifeste>` nécessite l'activation administrateur de
`LocalManifestFiles` (`winget settings --enable LocalManifestFiles`). Sans élévation,
exécuter l'installateur directement : `PromptForge-Setup-<version>.exe /VERYSILENT`.

## Remarque
Le SHA ci-dessus correspond au build local du 2026-12-05 ; il change à chaque reconstruction.