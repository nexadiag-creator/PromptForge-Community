# PromptForge

**Boîte à outils professionnelle d'ingénierie de prompts.**

Parcourez, filtrez, éditez, générez et exportez des prompts AI structurés — avec support multi-LLM (Claude, GPT, Gemini, Mistral, Groq, DeepSeek, et plus).

---

## Fonctionnalités

- **Bibliothèque de 86 prompts** classés dans 15 catégories (architecture, dev, review, security, performance, testing, devops, observability, database, business, workflow, session, gsm, meta, quality)
- **Multi-LLM** : chaque prompt existe en 4 à 9 variantes selon le LLM cible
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

v0.02.00 - Licence MIT (code uniquement ; voir LICENSE et THIRD_PARTY_NOTICES.md)
