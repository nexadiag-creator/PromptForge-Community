# PromptForge V0.03.00 — Checklist de qualification physique (Win10 / Win11)

> **Date** : 2026-12-05
> **Objet** : checklist **humaine, exécutable sur poste réel** (écran, interaction, redémarrage). Distincte des contrôles automatisés/offscreen.
> **Prérequis** : machine **jetable** (aucune donnée personnelle), installateur `PromptForge-Setup-0.2.1*.exe` (non signé), `PROMPTFORGE_DATA_DIR` de test.
> **Statuts** : PASS / FAIL / BLOCKED / NOT TESTED. Cocher chaque case et reporter la preuve (fichier, capture expurgée, log).
> **Référence détaillée** : `PROMPTFORGE_V030_PHYSICAL_QUALIFICATION.md` (Phases A–H).

## 0. Préparation (identité de version)
- [ ] `promptforge --version` → `PromptForge v0.2.1`
- [ ] Aucune bibliothèque embarquée requise (1er lancement vide attendu)
- [ ] Machine notée : Win10 = ______  Win11 = ______

## 1. Installation & cycle de vie (par OS)
- [ ] Installation silencieuse → exit 0, `%LOCALAPPDATA%\Programs\PromptForge`
- [ ] 1er lancement CLI → `stats` OK
- [ ] 1er lancement **GUI natif** (sans `QT_QPA_PLATFORM=offscreen`) → fenêtre visible
- [ ] Fermeture normale → process se termine proprement
- [ ] **Redémarrage Windows réel** → relance → prompts/favoris/géométrie persistants
- [ ] Réinstallation même version → données intactes
- [ ] Désinstallation → dossier programme supprimé, **données `%APPDATA%\PromptForge` préservées**
- [ ] Réinstallation après désinstallation → données toujours présentes
- [ ] (Si bump autorisé) mise à jour v1→v2 réelle — **NOT TESTED sinon**

## 2. GUI physique — navigation
- [ ] Recherche (insensible aux accents/casse)
- [ ] Filtres catégorie × fonction × LLM
- [ ] Favoris (ajout/retrait, persistance)
- [ ] Aperçu + bascule de variante LLM
- [ ] Variables : substitution + variables non résolues signalées
- [ ] Copier / Exporter (fichier réel écrit)
- [ ] **Dialogues natifs** ouvrir/enregistrer (chemins avec **espaces + accents**)

## 3. Scénarios anti-perte de données (OBLIGATOIRES)
- [ ] **Import d'un fichier dont l'ID existe** → refus, original intact, exit ≠ 0
- [ ] **Renommage vers un ID existant** → bloqué, les **deux** prompts intacts
- [ ] **Identifiant réservé** `con` / `nul` / `aux` / `com1` / `lpt1` / `prn` (+ variantes casse/extension) → refus propre, aucun fichier invalide
- [ ] (contrôle) empreintes SHA avant/après conservées

## 4. Scénario français complet
- [ ] Générer un prompt FR (accents)
- [ ] Sauvegarder → fermer/relancer → retrouver
- [ ] Recherche accentuée **et** non accentuée
- [ ] Exporter → réimporter → comparer champs/contenu (réserve honnête : Markdown non lossless)

## 5. Limite 2 MiB
- [ ] Prompt > 2 MiB → sauvegarde **refusée** explicitement
- [ ] Aucun fichier partiel/corrompu laissé ; prompts existants intacts
- [ ] Prompt sous la limite → fonctionne

## 6. Qt minimum (PySide6 6.6.0)
- [ ] Tests automatisés 6.6.0 → CONFIRMÉ (rapporté)
- [ ] **GUI physique** avec binaire bundlé 6.6 → NOT TESTED (payload 6.12.1)

## 7. Apparence (inspection humaine)
- [ ] Thème **sombre** : lisibilité, pas de texte tronqué/chevauchement
- [ ] Thème **clair** (`PROMPTFORGE_THEME=light`) : lisibilité, cohérence
- [ ] FR **et** EN : aucun mojibake (`Ã`, `â€`), accents corrects
- [ ] Captures **expurgées** conservées (confidentialité) : O/N

## 8. Synthèse à remplir
| OS | Install | GUI | Data-loss (3) | FR | 2 MiB | Reboot | Lifecycle | Verdict |
|---|---|---|---|---|---|---|---|---|
| Win10 | | | | | | | | |
| Win11 | | | | | | | | |

## 9. Décision
- [ ] Qualification physique **VALIDÉE** (Win10 + Win11, tous les blocs PASS)
- [ ] Signature de l'installateur obtenue
- [ ] Autorisation Lot 3 (distribution) — **NO-GO tant que non coché**

> **Interdit** : déclarer « prêt pour distribution » si un seul bloc obligatoire est FAIL/BLOCKED/NOT TESTED. Version `0.2.1` inchangée ; aucune publication sans autorisation explicite.