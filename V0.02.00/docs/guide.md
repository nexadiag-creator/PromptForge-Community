# Guide d'utilisation

## Interface en ligne de commande (CLI)

L'interface CLI utilise la bibliothèque [Rich](https://rich.readthedocs.io/) pour un affichage coloré et structuré.

### Commandes disponibles

```bash
promptforge --version           # Version
promptforge list                # Lister tous les prompts
promptforge list --category dev --llm claude
promptforge show ID            # Afficher un prompt (remplacer ID)
promptforge list --category architecture
promptforge search "<query>"    # Rechercher dans les prompts
promptforge export DOSSIER      # Exporter les prompts (un fichier par variante)
promptforge import FICHIER      # Importer un prompt Markdown
promptforge stats               # Statistiques de la bibliothèque
promptforge generate "<desc>"   # Générer un prompt
promptforge interactive         # Mode interactif
```

Remplacez `ID`, `DOSSIER` et `FICHIER` par vos valeurs : les chevrons seraient
interprétés comme une redirection par le shell. L'export CLI écrit un fichier par
variante LLM (`ID_llm.md` ou `ID_llm.txt`).

### Génération de prompts

```bash
# Génération simple (niveau staff par défaut)
promptforge generate "Concevoir une API REST avec versioning"

# Avec options explicites
promptforge generate "Auditer la sécurité du pipeline CI/CD" \
    --level staff \
    --category security \
    --function audit \
    --llm gpt \
    --save
```

**Niveaux disponibles** : `junior`, `mid`, `senior`, `staff`

Le niveau `staff` produit un prompt avec :
- Contexte stratégique et architectural
- Anti-patterns à éviter
- Résultats mesurables
- Checklist qualité
- Considérations transverses (sécurité, performance, maintenabilité)

### Filtrage

```bash
# Par catégorie
promptforge list --category database

# Par LLM
promptforge list --llm gemini

# Par fonction
promptforge list --function audit
```

---

## Interface graphique (GUI)

L'interface graphique est construite avec **PySide6** et un thème sombre professionnel.

### Lancement

```bash
promptforge-gui
```

### Disposition

```
┌──────────────────────────────────────────────────────────┐
│ ◆ PromptForge                  [+] [?]  LLM ▼ Fn ▼    │
├─────────┬──────────────┬────────────────────────────────┤
│ Recherche│              │  Preview │ Generator           │
│ Tags     │   Prompts    │  [LLM switcher]                │
│          │              │  ┌──────────────────────┐      │
│ Catégo-  │  ★ Audit    │  │  Contenu du prompt   │      │
│ ries     │  ★ Revie    │  │                      │      │
│          │  Design     │  └──────────────────────┘      │
│ All      │  Generate   │  Variables : [input] [input]   │
│ Dev      │              │  [Generate] [Edit] [Copy]     │
│ Secur..  │              │  [☆ Favorite] [Export]        │
├─────────┴──────────────┴────────────────────────────────┤
│ Bibliothèque utilisateur · catégories · variantes LLMs     │
└──────────────────────────────────────────────────────────┘
```

### Utilisation

1. **Filtrer** : sélectionnez une catégorie à gauche, ou utilisez la recherche
2. **Sélectionner** : cliquez sur un prompt dans la liste centrale
3. **Visualiser** : le contenu s'affiche dans l'onglet Preview
4. **Changer de LLM** : utilisez le sélecteur en haut de la prévisualisation
5. **Injecter des variables** : remplissez les champs dans la section Variables
6. **Générer** : cliquez sur Generate pour substituer les variables
7. **Éditer** : Ctrl+E pour ouvrir l'éditeur
8. **Favoris** : cliquez sur ☆ pour marquer un prompt

### Assistant de génération

L'onglet **Generator** vous permet de créer un prompt à partir d'une description :

1. Décrivez ce que vous voulez en langage naturel
2. Choisissez le niveau (junior → staff)
3. Cliquez **Auto-Suggest** pour proposer une catégorie et une fonction (avec une bibliothèque vide, la suggestion s'affiche dans la barre de statut ; les listes restent vides)
4. Cliquez **Generate Prompt** pour produire le prompt structuré
5. Prévisualisez le résultat
6. Cliquez **Save to Library** pour l'ajouter à votre bibliothèque

### Raccourcis clavier

| Raccourci | Action |
|---|---|
| `Ctrl+N` | Nouveau prompt |
| `Ctrl+E` | Éditer le prompt courant |
| `Suppr` | Supprimer le prompt courant |

### Personnalisation

L'interface utilise les couleurs définies dans `src/promptforge/theme.py`. Vous pouvez modifier :

- `DARK_BG`, `DARKER_BG`, `SURFACE` — fonds
- `ACCENT`, `ACCENT_GLOW` — couleurs d'accentuation
- `TEXT`, `TEXT_DIM`, `TEXT_MUTED` — couleurs de texte
- `GREEN`, `ORANGE`, `RED` — couleurs sémantiques
