# UI/Layout technical changelog (dev local)

## 2026-12-06 (v0.3.0-dev, commits locaux sur `fix/import-markdown-collision-protection`)

### Commits (reference Git)
- `d4d3990` gui: rebuild dev-first 3-pane workbench (sidebar/list/detail)
- `28c6c40` gui: add 1200x700 layout + assisted prompt builder options
- `9f1ac93` v0.03.0-dev: GUI layout fixes, assisted generator UX, incremental UI extraction
- `3aafaf9` v0.03.0-dev: make new prompt editor scrollable and compact
- `a132bf7` v0.03.0-dev: generator clear-selections and unsaved-change indicator
- `ae95b8a` v0.03.0-dev: extract generator panel into GeneratorUIMixin module
- `f89239b` v0.03.0-dev: extract sidebar UI into SidebarUIMixin module (**dernier commit local / HOLD apres**)

### Changements livres (cumul)
- Fenetre : defaut 1200x600, minimum 900x560 ; restauration geometrie clampee (maximized/fullscreen/hors ecran/taille absurde).
- Generator : boutons Generate/Save epingles hors scroll ; options assistees repliables ; scroll vertical interne ; labels FR/EN selon langue UI ; apercu instruction composee ; tooltips ; reset/tout deselectionner ; indicateur modifications non enregistrees.
- Generator layout : Level/Category/Function/LLM sur 2 lignes (pas de debordement horizontal a 1200x600).
- UX : etat vide actionnable, selection conservee au refresh, compteur/placeholder/clear recherche.
- Editeur : scroll vertical, boutons Save/Cancel visibles, taille compacte par defaut (640x620, min 560x460), indicateur `*` modifications non enregistrees.
- Structure : extractions `_build_*` + modules `ui_layout.py`, `ui_state.py`, `ui_widgets.py`, `generator_ui.py` (`GeneratorUIMixin`), `sidebar_ui.py` (`SidebarUIMixin`).
- Tests offscreen/non visuels ajoutes (geometrie, combos largeur, actions visibles hors scroll, options repliees, refresh selection, tailles smoke, editeur dirty marker, compose_description cas limites).

### Validation (rapportee / verifiable)
- Verification rapportee avant `f89239b` : Ruff PASS, mypy PASS, pytest **261 passed / 4 skipped** (offscreen/non visuel). `scripts/verify.ps1` egalement PASS lors de l'audit local.
- Validation humaine Windows 10 : **PASS** (confirmation utilisateur, build local). Perimetre controle manuellement ; ne valide pas toutes les configurations materielles/DPI/scenarios.
- Windows 11 : **HORS PERIMETRE** (aucune compatibilite revendiquee, non presente comme echec).
- DPI 125%/150% : **NOT TESTED**.
- Distribution/signature/installation/update/uninstall/publication : **NO-GO**.
