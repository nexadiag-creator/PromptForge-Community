# PROMPTFORGE V0.3.0 — QUALIFICATION PHYSIQUE WINDOWS 10

> **Date** : 2026-12-05 · commit qualifié `b693d850cf69ebb8b337b04338def28d041d7bcc`
> **Périmètre** : Windows 10 réel. **Windows 11 NOT TESTED.**
> **Statuts** : `PASS` / `FAIL` / `PARTIAL` / `BLOCKED` / `NOT TESTED` / `NOT PROVEN`.

## 1. Environnement matériel & logiciel exact

| Élément | Valeur |
|---|---|
| OS | Microsoft Windows 10 Pro |
| Version | 10.0.19045 (BuildNumber 19045) |
| Architecture | 64-bit, x64-based PC |
| RAM | ~15,9 Go |
| Espace disque libre (C:) | ~183,7 Go |
| Écran | 1366×768, 32 bpp (mise à l'échelle non inspectée) |
| PowerShell | 7.7.0 |
| Python (informatif) | 3.12.10 |
| Qt/PySide6 embarqué/mesuré | 6.12.1 |
| Version applicative | **0.2.1** |

## 2. État Git (avant/après, inchangé)

- Branche `fix/import-markdown-collision-protection` ; **HEAD `b693d850cf69ebb8b337b04338def28d041d7bcc`** (avant=après).
- `main` `b0c2091f3bf70a512ce790c1a515464d6ef57f5d`, tag `v0.2.1` `bc3ce8a75a75384fab90d074d6c63ddedbc53227`.
- `M PROMPTFORGE_WINGET_DISTRIBUTION_PLAN.md`, `?? PROMPTFORGE_V030_WORK_PLAN.md`, `?? archive/` (non stagés, non touchés).
- **Aucun** commit/push/PR/tag/release ; **aucune** opération destructive. 

## 3. Phase A `PASS`
État Git + env réels. 

## 4. Phase B `PASS`
Environnement isolé : `PROMPTFORGE_DATA_DIR=<temp>`, données **synthétiques**, **`%APPDATA%\PromptForge` NON utilisé/lu/modifié**, hors dépôt. 

## 5. Phase C — installation réelle `NOT TESTED` / `PARTIAL`
- **Aucune nouvelle installation** faite (auth + artefact requis). 
- Artefact installateur historique **non re-vérifié ici** + **non installé** + **non reconstruit**. 
- Installation silencieuse + smoke **PASS** déjà prouvée (Lot2), mais **cette passe physique n'installe pas**. 
- Signature Authenticode `NOT TESTED` (pas de cert, pas artificielle). 

## 6. Phase D — GUI physique humaine `NOT TESTED`
- Rendu **offscreen** + inspection programmatique `PASS`, mais **pas** inspection humaine physique desktop ; pas d'entrée image. 
- Thèmes clair/sombre offscreen `PASS` ; physique `NOT TESTED`. 
- Navigation/clavier/éditeur physiques `NOT TESTED`. 

## 7. Phase E — fonctionnel synthétique `PASS` (automatisé, pas humain physique)
Suite commitée `b693d85` : **231 passed / 4 skipped** + `ruff`/`compileall`/`mypy strict`. 
Scénarios couverts (isolés, synthétique) : 1ᵉʳ lancement, création/modif/sauvegarde, favori, recherche/filtre, génération+save, **unicité id inter-catégories**, import JSON valide/invalide, **JSON >2 Mio refus**, Markdown valide/invalide, export JSON/MD, sauvegarde/restauration temp, messages d'erreur, **anti-perte**. 

## 8. Phase F — persistance & cycle de vie `PASS` auto / `NOT TESTED` physique
Fermeture/relance + persistance synthétique `PASS`. **Reboot Windows réel `NOT TESTED` (pas de restart auto, auth requise).** Reconnexion `NOT TESTED`. 

## 9. Phase G — désinstallation `NOT TESTED`
**Aucune désinstallation faite (auth).** Présentation composants/données préservées faite. `%APPDATA%` intact. 

## 10. Phase H `PASS`
Git inchangé, `%APPDATA%` non touché, artefacts conservés, rien publié. 

## Réserves
`NOT TESTED/PARTIAL/BLOCKED` : install physique, GUI humaine, clair/sombre physique, **Win11**, **reboot réel**, reconnexion, **désinstall**, **v1→v2**, **signature**, mise à l'échelle, CI distante. 

## 11/12. Verdict
1. Automatisé : **PASS** (231/4 + qualité). 
2. **Qualification physique Windows 10 : `PARTIAL`** (env + synthétique + offscreen `PASS`, mais pas inspection humaine + pas install/reboot/désinstall physique réels + pas preuve signature). 
3. **Windows 11 : NOT TESTED.** 
4. **Distribution publique : NO-GO.** 

**Rien modifié, rien commité/publié. `0.2.1`, invariants intacts, `%APPDATA%`, no private 86.**


## Addendum 2026-12-06 (consolidation documentaire)

- Validation visuelle humaine Windows 10 : **PASS utilisateur** (build local, checklist confirmée) — mise à jour de statut par retour utilisateur ; ne remplace pas les phases install/reboot/désinstallation qui restent NOT TESTED.
- Windows 11 : **HORS PÉRIMÈTRE** (décision de périmètre ; pas une preuve d'incompatibilité).
- DPI 125%/150% : **NOT TESTED**.
- Distribution : **NO-GO**.
- Dernier commit local de référence : `f89239b` (SidebarUIMixin). HOLD après ce commit.
