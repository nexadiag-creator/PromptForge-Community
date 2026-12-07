# PromptForge

**Boîte à outils professionnelle d'ingénierie de prompts.**

Parcourez, filtrez, éditez, générez et exportez des prompts structurés — avec neuf libellés LLM intégrés (Claude, GPT, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot). Aucun fournisseur n'est appelé.

---

## Fonctionnalités

- **Bibliothèque utilisateur vide au départ** : vous créez ou importez vos propres prompts ; les catégories apparaissent avec vos données
- **Libellés LLM** : chaque prompt peut contenir une ou plusieurs variantes étiquetées par cible (Claude, GPT, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot) ; ce sont des libellés, pas des intégrations.
- **Générateur de prompts** : décrivez votre besoin en langage naturel → prompt structuré niveau staff-engineer
- **Interface graphique** (PySide6) : filtrage multi-critères, édition, favoris, export
- **Interface CLI** (Rich) : listage, recherche, export, génération
- **Filtrage** par catégorie, fonction, LLM, tags, recherche textuelle
- **Variables** : injection de `{{VARIABLES}}` dans les prompts
- **Favoris** : marquez vos prompts préférés
- **Export** : Markdown ou texte brut

## Prise en main rapide

```bash
# Lister tous les prompts
promptforge list

# Chercher un prompt
promptforge search "architecture C4"

# Générer un prompt staff-engineer
promptforge generate "Audit Django REST API sécurité" --save

# Lancer l'interface graphique
promptforge-gui
```

## Guides

| Document | Description |
|---|---|
| [Guide d'utilisation](guide.md) | Manuel complet CLI + GUI |
| [Tutoriel](tutorial.md) | Pas à pas pour débutants |
| [Générateur de prompts](generator.md) | Créer des prompts sur mesure |
| [Développement](development.md) | Installer, tester, contribuer |

---

v0.2.1 - Licence MIT (code uniquement ; voir ../LICENSE et ../THIRD_PARTY_NOTICES.md)
