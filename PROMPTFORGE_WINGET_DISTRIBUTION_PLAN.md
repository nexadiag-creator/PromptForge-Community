# PROMPTFORGE WINGET / UNIGETUI DISTRIBUTION PLAN

## 5.1 Découvertes WinGet

Au cours de la Phase 3, une analyse du gestionnaire de paquets Windows (WinGet) a été effectuée afin d'évaluer la possibilité de publier PromptForge via ce canal. Il en est ressorti (état de référence du projet, **non re-vérifié en direct** dans cette passe) que PromptForge n'est pas actuellement inscrit comme package officiel dans les repositories WinGet. Aucune tentative d'inscription ou de soumission de manifest n'a été effectuée à ce jour. L'absence de manifest officiel signifie qu'aucune automatisation de mise à jour via WinGet n'est en place.

## 5.2 Limitation WinGet

Les principales limitations identifiées concernant la distribution via WinGet sont :

- Pas de manifest officiel créé ou soumis à la communauté WinGet.
- Aucun numéro de version automatisé ni vérification de mise à jour depuis les repositories officiels.
- Le nom `promptforge` n'est pas répertorié comme package PromptForge dans la galerie WinGet (état de référence, **non re-vérifié en direct**) ; aucune installation qualifiée via `winget install promptforge` n'est documentée.
- Les contraintes de packaging (package code-only, pas de prompts privés inclus) doivent être respectées dans tout futur manifeste.

## 5.3 Découvertes UniGetUI

L'alternative UniGetUI a également été évaluée pendant la Phase 3. Contrairement à WinGet, UniGetUI offre une approche différente pour la gestion des packages sur Windows, mais les mêmes contraintes s'appliquent :

- PromptForge n'est pas présent dans les repositories UniGetUI par défaut.
- Aucun fichier de manifeste (manifest ou profile) n'a été créé pour UniGetUI.
- La découverte principale est que les deux gestionnaires (WinGet et UniGetUI) nécessitent un fichier de manifeste formel pour fonctionner, et qu'aucun n'a été produit pour PromptForge à ce jour.

## 5.4 Découvertes PyPI

L'analyse de la situation concernant PyPI (état de référence du projet, **non re-vérifié en direct** lors de cette passe) :

- Le nom PyPI `promptforge` est **occupé par un projet tiers**. Il ne doit **pas** être présenté comme disponible pour PromptForge Community.
- PromptForge Community n'est **pas publié** sur PyPI sous un nom vérifié.
- Le projet est distribué sous forme de package local/code-only : le `pyproject.toml` déclare `version = "0.2.1"`.
- L'outil `pip-audit` ne concerne que les dépendances tierces ; le package local PromptForge n'est pas publié sur PyPI et n'est pas audité par cet outil (comme indiqué dans SECURITY.md).
- Aucun fichier `setup.py` ou configuration de publication PyPI n'a été configuré.

## 5.5 Noms candidats

Aucun nom de package candidat n'a été officiellement enregistré ni réservé sur les trois canaux examinés (WinGet, UniGetUI, PyPI). La volonté actuelle est de garder la distribution en tant que package local, sans publication externe sur ces canaux pour le moment.

Les noms qui pourraient être envisagés à l'avenir (non réservés pour l'instant) :
- `promptforge` (déjà occupé sur PyPI par un tiers ; **ne pas présenter comme disponible pour PromptForge Community**)
- `promptforge-community` (candidat non réservé)
- `NexaDiag.PromptForgeCommunity` (candidat WinGet non réservé, **non soumis et non qualifié**)

## 5.6 Conclusion WinGet / UniGetUI

En conclusion, l'analyse de la Phase 3 montre que :

- Il n'existe **aucun** manifeste WinGet ni profile UniGetUI pour PromptForge.
- Le nom PyPI `promptforge` est **occupé par un tiers** (état de référence du projet, non re-vérifié en direct) ; PromptForge Community n'est **pas publié** sur PyPI.
- Les builds locales (wheel et sdist) portent la version **0.2.1** selon les métadonnées du projet.
- Aucune soumission de manifest n'a été effectuée sur aucun des trois canaux examinés.
- Le statut actuel est **GO SOUS CONDITIONS** : la release v0.2.1 est destinée à une distribution locale (artefacts Python) et n'est **pas qualifiée** pour WinGet, UniGetUI ou PyPI. Toute future publication sur WinGet, UniGetUI ou PyPI nécessiterait la création de manifests/formats appropriés, la validation que les contenus privés ne fuient pas dans l'archive, et une décision explicite sur le moment et la manière de procéder.

---

*Document produit lors de la Phase 3 — Dernière révision : 2026-12-02*