# Tutoriel

## 1. Explorer la bibliothèque

```bash
promptforge stats
```

Vous obtenez un résumé : nombre de prompts, catégories, LLMs disponibles.

```bash
promptforge list
```

La liste complète apparaît avec titre, catégorie, fonction et nombre de variantes.

```bash
promptforge list --category architecture
```

Filtrez par catégorie pour ne voir que ce qui vous intéresse.

## 2. Trouver un prompt

```bash
promptforge search "C4 model"
```

```bash
promptforge search "Django security"
```

La recherche explore les titres et descriptions.

## 3. Utiliser un prompt

```bash
promptforge show system_design_c4
```

Le prompt s'affiche avec ses variantes. Pour voir une variante spécifique :

```bash
promptforge show system_design_c4 --llm gemini
```

## 4. Générer un prompt sur mesure

```bash
promptforge generate "Analyser les vulnérabilités de sécurité d'une API Django REST" \
    --level staff \
    --category security \
    --function audit \
    --llm claude \
    --save
```

Le prompt est généré, affiché, et sauvegardé dans la bibliothèque.

Vérifiez :

```bash
promptforge list --category security
```

Vous devriez y voir votre nouveau prompt.

## 5. Utiliser l'interface graphique

```bash
promptforge-gui
```

### Scénario : préparer une revue de code

1. Dans le panneau gauche, cliquez sur la catégorie **Review**
2. Dans la barre de recherche, tapez "code review"
3. Sélectionnez **Code Review Staff Level**
4. Dans le sélecteur LLM, choisissez **Claude**
5. Lisez le prompt dans la prévisualisation
6. Cliquez sur **Copy** pour le copier dans le presse-papier
7. Collez-le dans votre chat Claude avec le code à reviewer

### Scénario : créer un prompt personnalisé

1. Allez dans l'onglet **Generator**
2. Tapez : _Créer une stratégie de cache Redis pour une API Django avec invalidation par événements_
3. Vérifiez que le niveau est **Staff Engineer**
4. Cliquez **Auto-Suggest** → la catégorie et fonction sont détectées
5. Cliquez **Generate Prompt**
6. Lisez le résultat dans la prévisualisation
7. Si satisfait, cliquez **Save to Library**

## 6. Exporter

```bash
# Exporter un prompt en Markdown
promptforge show system_design_c4 > mon_prompt.md

# Exporter tous les prompts
promptforge export ./export --format md

# Exporter une catégorie spécifique
promptforge export ./export --category security --format md
```

## 7. Manipuler les variables

Certains prompts contiennent des `{{VARIABLES}}` à personnaliser.

Dans la GUI :
1. Sélectionnez un prompt avec variables
2. Les champs de saisie apparaissent dans la section **Variables**
3. Remplissez les valeurs
4. Cliquez **Generate** pour substituer

En CLI :
```bash
promptforge interactive
```
Le mode interactif vous guidera à travers les filtres et la saisie des variables.

## 8. Gérer les favoris

Dans la GUI, cliquez sur l'étoile ☆ à côté d'un prompt pour le marquer comme favori. Les prompts favoris apparaissent en haut de la liste avec une étoile ★.

Les favoris sont persistés dans le fichier `favorites.json` (répertoire utilisateur plateforme ; voir `core/paths.py`, surcharge possible via `PROMPTFORGE_DATA_DIR`).

## 9. Migrer depuis d'autres outils

Vous pouvez importer un prompt existant au format Markdown :

```bash
promptforge import mon_prompt.md --category dev
```

Le format attendu est un titre Markdown (`# Titre`) suivi du contenu du prompt. Un `## Expected Result` optionnel peut être inclus.
