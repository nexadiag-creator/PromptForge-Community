# PromptForge — Professional Prompt Engineering Toolkit

**Statut :** Version v0.02.00 - Analyse code source validée

**Ce que le code fait réellement :**
Outil de génération et de gestion de prompts IA, organisé par catégorie, fonction et LLM. 86 prompts, 15 catégories, 9 LLMs, 15 fonctions, 97 tests automatisés. GUI PySide6 + CLI. Library au format JSON avec variantes par LLM et injection de variables {{PLACEHOLDERS}}.

**Preuves code :**
- Bibliothèque de 86 prompts JSON organisés par 15 catégories dans `src/promptforge/assets/library/`
- Moteur de bibliothèque (`library.py`) avec chargement, filtrage, recherche et migration de versions
- Modèles de données (`models.py`) pour Prompt, Category, LLMVariant avec validation
- Détection automatique de variables {{PLACEHOLDERS}} et remplissage dans la GUI
- 9 fournisseurs LLM supportés : Claude, GPT-4, Gemini, Mistral, Groq, DeepSeek, OpenRouter, Cerebras, Copilot
- 15 fonctions de prompt couvrant Architecture, Dev, Review, Security, Business, Workflow, Session, Database, GSM, Meta, DevOps, Quality, Testing, Performance, Observability
- 97 tests automatisés (pytest), avec isolation des assets via copies temporaires et garde d'intégrité des prompts packagés

**Fonctionnalités codées :**
- `src/promptforge/gui.py` — application desktop PySide6 avec interface organisable par catégories
- `src/promptforge/cli.py` — interface terminal en ligne de commande pour gestion rapide de prompts
- `src/promptforge/core/models.py` — modèles de données (Prompt, Category, LLMVariant)
- `src/promptforge/core/library.py` — moteur de bibliothèque (charger, filtrer, rechercher, migrer)
- `src/promptforge/assets/library/` — bibliothèque de prompts (JSON), organisés par catégorie
- Variables {{PLACEHOLDERS}} détectées automatiquement, remplissage dans la GUI
- Système de favoris et persistance des sessions
- Export Markdown ou Texte vers fichier
- Scripts : migrate.py (migration V0.01.00 → V0.02.00), generate_variants.py

**Stack réelle :** Python 3.11+, PySide6, Rich, pytest, JSON. Licence code : MIT (voir V0.02.00/LICENSE). Contenus prompts non couverts (voir AUDIT_PROVENANCE_PROMPTS.md).

**Modèle économique suggéré :** achat unique ou abonnement pour ingénieurs de prompts et équipes IA.

**Différenciateur réel (validé par code analyse) :**
Toolkit complet de génie de prompts avec organisation multidimensionnelle (catégorie × fonction × LLM) contrairement aux simples gestionnaires de prompts. Preuve technique : injection de variables {{PLACEHOLDERS}} tracée dans 86 prompts sur 15 catégories × 9 LLMs, et système de migration de bibliothèque (migrate.py) validé par 39 tests.