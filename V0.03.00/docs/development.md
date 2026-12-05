# Développement

## Installation

```bash
git clone https://github.com/nexadiag-creator/PromptForge-Community.git
cd PromptForge-Community/V0.03.00
pip install -e ".[dev]"
```

Cette commande installe le paquet en mode développement et crée les entrées `promptforge` (CLI) et `promptforge-gui` (GUI).

Sous Linux sans affichage, utilisez `QT_QPA_PLATFORM=offscreen pytest -q` et installez les
bibliothèques Qt indiquées dans `.github/workflows/ci.yml`.

## Structure du projet

```
src/promptforge/
├── __init__.py          # Version, exports
├── cli.py               # Interface CLI (Rich)
├── gui.py               # Interface graphique (PySide6)
├── editor.py            # Éditeur de prompts
├── generator.py         # Générateur de prompts
├── theme.py             # Constantes de thème (couleurs, polices)
├── core/
│   ├── __init__.py
│   ├── models.py        # Dataclasses (Prompt, Category, LLMVariant)
│   └── library.py       # Gestion de la bibliothèque JSON
└── assets/
    └── library/
        └── .gitkeep        # Répertoire vide dans l'édition publique code-only

# Données utilisateur (favoris, géométrie, bibliothèque utilisateur) :
# écrites dans le répertoire utilisateur plateforme (voir core/paths.py,
# PROMPTFORGE_DATA_DIR), pas dans les assets packagés.
tests/
├── test_library.py           # Tests bibliothèque/CRUD/export/import (isolés)
├── test_generator.py         # Tests du générateur
├── test_security.py          # Tests sécurité/chemins/IDs
├── test_layered_library.py   # Tests stockage layered Core/Library
├── test_packaging_leak.py    # Tests non-fuite packaging code-only
├── test_functional_matrix.py # Matrice fonctionnelle (fixture synthétique)
├── test_cli_filters.py       # Filtres CLI --function/--llm
├── test_gui_ordering.py      # Ordre d'affichage GUI
└── test_release_metadata.py  # Version 0.2.1 et bibliothèque vide
```

## Stockage Core/Library (layered)

Depuis la séparation Core/Library (M2/M3) :

- les assets packagés sont traités comme **lecture seule** ;
- la bibliothèque utilisateur, les favoris et la géométrie de fenêtre sont écrits dans le **répertoire utilisateur plateforme** (voir `core/paths.py`, surcharge possible via `PROMPTFORGE_DATA_DIR`) ;
- les distributions **code-only** excluent `assets/library/prompts/` et `assets/library/categories.json`.

## Format d'un prompt

Chaque prompt est un fichier JSON avec cette structure :

```json
{
  "id": "identifiant_unique",
  "title": "Titre du prompt",
  "category": "dev",
  "function": "audit",
  "description": "Description courte",
  "context": "Contexte d'utilisation",
  "source": "Origine du prompt",
  "tags": ["tag1", "tag2"],
  "expected_result": "Résultat attendu",
  "variables": ["PROJECT_NAME", "LANGUAGE"],
  "variants": {
    "claude": {
      "llm": "claude",
      "prompt": "Contenu du prompt pour Claude...",
      "notes": "Variante Claude",
      "system_prompt": ""
    },
    "gpt": { "...": "..." },
    "gemini": { "...": "..." },
    "mistral": { "...": "..." }
  }
}
```

## Lancer les tests

```bash
# Tous les tests
pytest tests/ -v

# Tests spécifiques
pytest tests/test_generator.py -v
pytest tests/test_cli_filters.py -v

# Avec couverture (nécessite pytest-cov, non inclus dans les dépendances minimales)
pip install pytest-cov
pytest tests/ --cov=promptforge
```

## Ajouter un prompt

### Manuellement

1. Ouvrez le répertoire utilisateur PromptForge (voir `core/paths.py` ou `PROMPTFORGE_DATA_DIR`).
2. Créez `library/prompts/<category>/<id>.json` sous ce répertoire.
3. Relancez PromptForge ou utilisez le rechargement de la bibliothèque.
4. Validez le JSON avec un import ou un test local.

Ne placez pas les prompts utilisateur dans `src/promptforge/assets` : ce répertoire
appartient au paquet installé et n'est pas destiné au stockage modifiable.

### Via le générateur

```python
from promptforge.generator import generate

prompt = generate(
    description="Votre idée en langage naturel",
    level="staff",
    category="dev",
    function="audit",
    llm="claude",
)
prompt.save_to_library(library_dir)
```

### Génération

Utilisez l'onglet **Generator** dans la GUI ou la commande `promptforge generate`.
Aucun script de génération privé ou temporaire n'est requis ni distribué.

## Ajouter une catégorie utilisateur

Créez simplement un sous-dossier dans `<user data dir>/library/prompts/<category>/`.
La bibliothèque détecte les catégories à partir des dossiers présents ; aucun manifeste
global n'est requis pour une bibliothèque utilisateur.

Pour améliorer les suggestions automatiques du générateur, ajoutez éventuellement des
mots-clés à `CATEGORY_HINTS` dans `generator.py`, puis ajoutez un test ciblé.

## Ajouter un LLM

1. Ajoutez le nom dans `LLM_CHOICES` dans `src/promptforge/core/models.py`
2. Le LLM sera disponible dans la GUI, le CLI et le générateur
3. Pour l’import Markdown, mettez aussi à jour la liste de détection dans
   `src/promptforge/core/library.py` (`import_markdown`)

## Bonnes pratiques

- **Ne commitez jamais de secrets** ou de clés API
- **Tous les prompts en anglais** (langue universelle d'audit)
- **ID en snake_case** anglais
- **Tests avant merge** : `pytest tests/ -v` doit passer
- **Respecter le format JSON** : un linter vérifie les champs requis
- **Fichiers audio/images** exclus via `.dockerignore` si présent
