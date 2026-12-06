# PROMPTFORGE V0.3.0-DEV - PLAN DE TRAVAIL (reference de continuite)

> **Statut** : plan mis a jour (consolidation documentaire 2026-12-06).
> **Perimetre** : `V0.03.00/` (v0.3.0-dev) ; `v0.2.1`, `V0.02.00/`, `main`, PR #6 intacts.
> **Branche/HEAD de reference** : `fix/import-markdown-collision-protection` @ `f89239b`.

## Decisions structurantes (etat actuel)

1. **Validation Windows 10 : PASS (utilisateur, build local)**.
   - Perimetre controle manuellement sur Windows 10 (checklist visuelle utilisateur).
   - Ne valide pas toutes les configurations materielles, DPI ou tous les scenarios possibles.
2. **Windows 11 : HORS PERIMETRE**.
   - Aucune compatibilite revendiquee ; non presente comme echec/incompatibilite demontree.
3. **DPI 125% / 150% : NOT TESTED**.
4. **Distribution : NO-GO**.
   - Aucun installateur/signature/publication/WinGet/PyPI pret ou autorise.
5. **HOLD apres `f89239b`**.
   - Dernier module extrait : `SidebarUIMixin` (`sidebar_ui.py`).
   - Aucune autre extraction/refactorisation dans la tranche documentaire.
6. **Aucun bump/push/merge/PR/tag/release/publication** sans feu vert explicite.

## Etat qualite (rapporte avant commit `f89239b`)
- Ruff : PASS
- mypy : PASS
- pytest : **261 passed, 4 skipped** (offscreen/non visuel)
- `scripts/verify.ps1` : PASS (audit local)

## Lots / suites

| Lot | Contenu | Etat |
|---|---|---|
| 1 | Qualification Windows 10 (validation utilisateur) | PASS (perimetre controle) |
| 1b | Windows 11 | HORS PERIMETRE |
| 1c | DPI 125%/150% | NOT TESTED |
| 2 | Installateur natif (si decide) | NON FAIT / NO-GO actuel |
| 3 | Manifests WinGet / UniGetUI reels | NON FAIT / NO-GO actuel |
| 4 | Bump `0.3.0` + release + publication | BLOQUE (autorisation/distribution) |

## Prochaines actions (quand autorisees)
1. Conserver HOLD architecture tant qu'aucun defaut Win10 reproductible ne l'impose.
2. Si defaut reproductible : correction ciblee + tests + commit local selectif.
3. Toute distribution future : decision explicite separee + preuves (install/update/uninstall/signature/build repro) ; ne pas deduire de Win10 PASS.
