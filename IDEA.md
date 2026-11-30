# PromptForge — Professional Prompt Engineering Toolkit

**Statut :** v0.02.00 — édition Community, code uniquement.

PromptForge est un outil local de création et de gestion de prompts structurés,
organisés par **catégorie**, **fonction** et **cible LLM**. Il fournit une interface
graphique PySide6, une interface CLI Rich et une bibliothèque Python. Il n’appelle
aucun service LLM et ne fournit aucun catalogue de prompts prêt à l’emploi.

## Périmètre public

- Le paquet installable contient uniquement le code, la licence et les notices
  tierces ; la bibliothèque utilisateur commence vide.
- Les prompts sont des fichiers JSON gérés par l’utilisateur dans son répertoire
  de données, jamais dans les assets du paquet.
- Les catégories, fonctions et cibles LLM sont des étiquettes utilisées pour
  organiser, filtrer et générer des prompts ; elles ne constituent pas une
  qualification de fournisseurs.
- Aucune donnée, rapport ou manifeste issu d’un environnement privé n’est distribué.

## Fonctions disponibles

- Bibliothèque : chargement, filtrage, recherche, import/export, validation et
  protection des chemins.
- Générateur local : suggestion de catégorie/fonction et production d’un prompt
  structuré selon le niveau choisi.
- GUI : navigation, édition, favoris, variables `{{PLACEHOLDERS}}`, copie et export.
- CLI : listage, recherche, affichage, import/export, statistiques, génération et
  mode interactif (`promptforge interactive`).

## Documentation

Voir `README.md` pour l’installation et `V0.02.00/docs/` pour le guide, le tutoriel,
le générateur et les notes de développement. Le code est sous licence MIT ; les
composants tiers sont décrits dans `V0.02.00/THIRD_PARTY_NOTICES.md`.
