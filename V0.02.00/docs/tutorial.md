# Tutoriel

L’édition Community commence avec une bibliothèque utilisateur vide. Les exemples
ci-dessous créent leurs propres données ; ils ne supposent aucun catalogue fourni.

## 1. Vérifier la bibliothèque

```bash
promptforge stats
```

Le nombre de prompts est `0` lors de la première exécution.

```bash
promptforge list
```

La liste est vide tant que vous n’avez pas ajouté ou généré de prompt.

## 2. Créer un premier prompt

```bash
promptforge generate "Créer une stratégie de cache Redis pour une API Django" \
    --level staff \
    --category performance \
    --function design \
    --llm claude \
    --save
```

La commande affiche l’ID généré. Utilisez cet ID dans les commandes suivantes ;
dans les exemples il est noté `<id>`.

## 3. Retrouver et afficher le prompt

```bash
promptforge list --category performance
promptforge search "cache Redis"
promptforge show ID
```

Pour afficher une variante spécifique :

```bash
promptforge show ID --llm claude
```

## 4. Utiliser l’interface graphique

```bash
promptforge-gui
```

### Scénario : reprendre le prompt généré

1. Sélectionnez la catégorie **performance** dans le panneau gauche.
2. Sélectionnez le prompt que vous venez de créer.
3. Choisissez la variante cible dans le sélecteur LLM.
4. Remplissez les variables proposées, puis cliquez sur **Generate**.
5. Cliquez sur **Copy** pour copier le résultat dans votre application LLM.

PromptForge ne contacte aucun fournisseur : il produit uniquement le texte du prompt.

### Scénario : créer un prompt dans la GUI

1. Allez dans l’onglet **Generator**.
2. Décrivez le besoin en langage naturel.
3. Cliquez sur **Auto-Suggest** pour proposer une catégorie et une fonction (avec une bibliothèque vide, la suggestion s'affiche dans la barre de statut).
4. Cliquez sur **Generate Prompt**, puis sur **Save to Library**.

## 5. Exporter

```bash
# Exporter tous les prompts au format Markdown
promptforge export ./export --format md

# Exporter une catégorie ou une fonction spécifique
promptforge export ./export --category performance --format md
promptforge export ./export --function design --format txt
```

L’export produit des fichiers Markdown ou texte propres. La redirection de
`promptforge show` vers un fichier n’est pas un export : `show` affiche un rendu
de console.

## 6. Manipuler les variables

Certains prompts contiennent des `{{VARIABLES}}` à personnaliser.

Dans la GUI :

1. Sélectionnez un prompt avec variables.
2. Les champs de saisie apparaissent dans la section **Variables**.
3. Remplissez les valeurs.
4. Cliquez sur **Generate** pour substituer les variables.

En CLI :

```bash
promptforge interactive
```

Le mode interactif guide à travers les filtres et la saisie des variables.

## 7. Gérer les favoris

Dans la GUI, cliquez sur l’étoile ☆ à côté d’un prompt pour le marquer comme favori.
Les prompts favoris apparaissent en haut de la liste avec une étoile ★.

Les favoris sont persistés dans le fichier `favorites.json` (répertoire utilisateur
plateforme ; voir `core/paths.py`, surcharge possible via `PROMPTFORGE_DATA_DIR`).

## 8. Importer un prompt Markdown

```bash
promptforge import mon_prompt.md --category dev
```

Le format attendu est un titre Markdown (`# Titre`), une section `## Prompt` contenant
le corps du prompt, et une section `## Expected Result` optionnelle. Sans section
`## Prompt`, tout le fichier est importé comme corps de prompt.
