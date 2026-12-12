"""Minimal, maintainable localization socle for PromptForge.

A small key→message catalog with safe fallback. Does NOT touch technical
identifiers, file names, error codes, or machine-readable CLI output.
Persisted preference lives in the user config dir (never a personal library;
tests must point PROMPTFORGE_CONFIG_DIR / PROMPTFORGE_DATA_DIR at a temp dir).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

DEFAULT_LANGUAGE = "fr"
SUPPORTED_LANGUAGES = ("fr", "en")

# French-first defaults; English fallback catalog. Keep technical tokens out.
_CATALOG: dict[str, dict[str, str]] = {
    "fr": {
        "app.title": "PromptForge",
        "menu.data": "Données",
        "menu.import": "Importer…",
        "menu.backup": "Sauvegarder…",
        "menu.restore": "Restaurer…",
        "menu.add_example": "Ajouter un exemple",
        "menu.validate": "Valider la bibliothèque",
        "menu.preferences": "Préférences",
        "prefs.title": "Préférences",
        "prefs.theme": "Thème",
        "prefs.theme.dark": "Sombre",
        "prefs.theme.light": "Clair",
        "prefs.language": "Langue",
        "prefs.restart": "Préférence enregistrée. Redémarrez l'application pour l'appliquer.",
        "about.title": "À propos de PromptForge",
        "about.description": "Bibliothèque locale de prompts avec protections d'intégrité des données.",
        "about.support_title": "Soutenir PromptForge",
        "about.support_text": "PromptForge Community est gratuit et développé pour la communauté. Si cet outil vous est utile, vous pouvez soutenir son développement et sa continuité.",
        "about.support_note": "Soutien entièrement facultatif. Toutes les fonctionnalités restent gratuites.",
        "about.support_link": "Soutenir sur Ko-fi",
        "action.new_prompt": "+ Nouveau prompt",
        "action.new_prompt.ctrln": "Créer un prompt (Ctrl+N)",
        "onboarding.empty": (
            "Bienvenue — votre bibliothèque est vide (c'est normal). "
            "Créez votre premier prompt (« + New Prompt » / Ctrl+N), "
            "importez une bibliothèque (menu Données ▸ Importer), "
            "et sauvegardez (menu Données ▸ Sauvegarder)."
        ),
        "validate.ok": "Bibliothèque valide : aucune erreur de chargement.",
        "validate.errors": "problème(s) détecté(s) (non masqués)",
        "save.error": "Erreur de sauvegarde",
        "restore.confirm": "Confirmer la restauration",
        "import.error": "Erreur d'import, rien n'a été écrit",
        "example.added": "Exemple original ajouté (supprimable, aucune donnée privée).",
        "header.new_prompt": "+ Nouveau prompt",
        "header.new_prompt.tip": 'Créer un nouveau prompt (Ctrl+N)',
        "header.data.tip": 'Importer, sauvegarder, restaurer, valider',
        "preview.generate.tip": "Générer le prompt avec les variables",
        "preview.edit.tip": "Modifier ce prompt (Ctrl+E)",
        "preview.copy.tip": "Copier le texte du prompt",
        "preview.fav.tip": "Ajouter/retirer des favoris",
        "preview.export.tip": "Exporter ce prompt vers un fichier",
        "generator.suggest.tip": "Auto-détecter catégorie et fonction depuis la description",
        "generator.options.tip": "Afficher/masquer les options assistées",
        "generator.task.tip": "Type de travail demandé (plusieurs choix possibles)",
        "generator.format.tip": "Format de sortie souhaité",
        "generator.detail.tip": "Niveau de détail de la réponse",
        "generator.audience.tip": "Public cible de la réponse",
        "generator.constraints.tip": "Contraintes à appliquer (plusieurs choix possibles)",
        "generator.clear_checks.tip": "Décoche toutes les cases assistées (les listes déroulantes sont conservées)",
        "generator.reset.tip": "Réinitialise toutes les options assistées (le texte libre est conservé)",
        "header.data": "Données",
        "filter.llm": "LLM :",
        "filter.function": "Fonction :",
        "filter.category": "Catégorie :",
        "filter.all_llms": "Tous les LLM",
        "filter.all_functions": "Toutes les fonctions",
        "filter.all_categories": "Toutes les catégories",
        "search.placeholder": "Rechercher des prompts…",
        "tags.placeholder": "Filtrer par tags…",
        "center.prompts": "Prompts",
        "preview.variables": "Variables",
        "preview.no_variables": "Aucune variable requise",
        "sidebar.all_prompts": 'Tous les prompts  ({count})',
        "preview.placeholder": 'Le contenu du prompt apparaîtra ici…',
        "preview.tab": 'Aperçu',
        "generator.tab": 'Générateur',
        "generator.preview_placeholder": 'Le prompt généré apparaîtra ici...',
        "status.load_errors": '⚠ {count} erreur(s) de chargement',
        "status.showing": 'affichés {visible}',
        "status.prompts": "{count} prompts",
        "status.variants": "{count} variantes",
        "status.categories": "{count} catégories",
        "status.llms": "{count} LLMs",
        "dialog.file.all": 'Tous les fichiers (*)',
        "dialog.file.manifest_json": 'Manifeste (*.json);;Tous les fichiers (*)',
        "dialog.file.import": 'PromptForge (*.md *.json);;Markdown (*.md);;JSON natif (*.json);;Tous les fichiers (*)',
        "preview.var_placeholder": "Entrer {var}...",
        "preview.generate": "Générer",
        "preview.edit": "Éditer",
        "preview.copy": "Copier",
        "preview.copy_prompt": "Copier le prompt",
        "preview.copy_all": "Tout copier",
        "preview.copied": "Copié",
        "preview.favorite": "☆ Favori",
        "preview.unfavorite": "★ Retirer des favoris",
        "preview.export": "Exporter",
        "preview.bulk_export": "Export groupé",
        "preview.system_prompt": "Prompt système",
        "preview.prompt": "Prompt",
        "preview.notes": "Notes",
        "preview.empty_title": "Sélectionner un prompt",
        "preview.empty_hint": "Choisissez un prompt dans la liste, ou créez-en un nouveau.",
        "preview.empty_library": "Votre bibliothèque est vide.\nCliquez sur « + Nouveau » pour créer votre premier prompt.",
        "preview.no_results": "Aucun prompt ne correspond aux filtres.\nCtrl+N nouveau · Ctrl+Shift+K effacer la recherche.",
        "preview.no_system_prompt": "Aucun prompt système défini.",
        "preview.no_notes": "Aucune note.",
        "generator.desc_label": "Décrivez ce que le prompt doit faire :",
        "generator.placeholder": "ex. Auditer une API Django REST pour des vulnérabilités…",
        "generator.level": "Niveau :",
        "generator.category": "Catégorie :",
        "generator.function": "Fonction :",
        "generator.llm": "LLM :",
        "generator.auto_suggest": "Auto-suggestion",
        "generator.generate": "Générer le prompt",
        "generator.save": "Enregistrer",
        "generator.saved": "Enregistré !",
        "status.ready": "Prêt",
        "lang.current": "Langue actuelle",
        "data.location": "Vos données sont stockées dans {path}.",
        "import.title": "Importer",
        "import.done": "Importé : {count} élément(s).\n{items}",
        "import.collision_note": "Une collision serait refusée ; aucune donnée existante n'a été écrasée.",
        "import.error.title": "Erreur d'import",
        "import.refused": "Import refusé, rien n'a été écrit :\n{error}",
        "backup.dir_title": "Dossier de sauvegarde",
        "backup.title": "Sauvegarder",
        "backup.name_label": "Nom de la sauvegarde (optionnel) :",
        "backup.done.title": "Sauvegarde",
        "backup.done": "Sauvegarde créée :\n{path}\n(Empreintes SHA-256 + favoris.)",
        "backup.error.title": "Erreur de sauvegarde",
        "restore.pick_title": "Restaurer — choisir manifest.json",
        "restore.dir_title": "Répertoire de destination (doit permettre un nouveau dossier)",
        "restore.confirm.title": "Confirmer la restauration",
        "restore.confirm.body": (
            "Restaurer la sauvegarde :\n{backup}\n\nvers (nouveau dossier) :\n{target}\n\n"
            "La restauration prépare puis vérifie avant de basculer ; aucune donnée existante n'est supprimée.\n"
            "Confirmer ?"
        ),
        "restore.done.title": "Restauration",
        "restore.done": "Restauration vérifiée :\n{path}",
        "restore.error.title": "Erreur de restauration",
        "restore.failed": "Échec, rien n'a été perdu :\n{error}",
        "validate.title": "Validation",
        "validate.error_title": "Validation — erreurs",
        "validate.error_body": "{count} problème(s) détecté(s) (non masqués) :\n{errors}",
        "validate.more": "\n…",
        "validate.ok_body": (
            "Bibliothèque valide : {count} prompt(s), aucune erreur de chargement.\n"
            "Cela ne prouve pas une restauration physique Windows."
        ),
        "validate.failed": "Impossible de valider : {error}",
        "example.name": "Exemple PromptForge (supprimable)",
        "example.description": "Exemple original facultatif ; supprimable ; séparé de vos données.",
        "example.expected": "Un résultat clair et structuré.",
        "example.prompt": "Rédige un résumé clair et structuré de {{SUJET}} en français.",
        "example.notes": "Exemple original supprimable.",
        "example.added.title": "Exemple ajouté",
        "example.added.body": "Exemple original ajouté (supprimable, aucune donnée privée).",
        "example.error.title": "Exemple",
        "example.error_body": "Non ajouté (collision/erreur), rien n'a été écrasé : {error}",
        "example.error": "Non ajouté : {error}",
        "menu.edit": "Éditer",
        "menu.duplicate": "Dupliquer",
        "menu.delete": "Supprimer",
        "menu.toggle_favorite": "Ajouter/Retirer des favoris",
        "menu.open_folder": "Ouvrir le dossier",
        "delete.title": "Supprimer le prompt",
        "delete.body": "Supprimer « {title} » ?\nUne copie de sauvegarde est conservée dans le dossier backups.",
        "delete.error.title": "Erreur de suppression",
        "export.nothing.title": "Rien à exporter",
        "export.nothing.body": "Aucun prompt ne correspond aux filtres actuels.",
        "export.dir_title": "Exporter tous les prompts vers…",
        "export.done.title": "Export terminé",
        "export.done.body": "Exporté {count} fichier(s) de prompt vers :\n{path}",
        "export.error.title": "Erreur d'export",
        "export.save_title": "Exporter le prompt",
        "export.done_short": "Exporté !",
        "duplicate.error.title": "Erreur de duplication",
        "status.deleted": "Prompt supprimé : {id}",
        "generation.input.title": "Entrée requise",
        "generation.input.body": "Veuillez décrire ce que le prompt doit faire.",
        "generation.error.title": "Erreur de génération",
        "status.generated": "Prompt généré prêt",
        "status.unresolved": "Variables non résolues : {vars}",
        "copy.done": "Copié !",
        "open_folder.error.title": "Ouvrir le dossier",
        "open_folder.unsafe": "Chemin de prompt non sûr ; impossible d'ouvrir le dossier.",
        "editor.title.edit": "Modifier le prompt",
        "editor.title.new": "Nouveau prompt",
        "editor.metadata": "Métadonnées",
        "editor.field.title": "Titre :",
        "editor.ph.title": "Titre du prompt (ex. Code Review — FinOps)",
        "editor.field.id": "ID :",
        "editor.ph.id": "ID auto-généré (ex. code_review_finops)",
        "editor.field.category": "Catégorie :",
        "editor.new_category": "Nouvelle catégorie…",
        "editor.ph.new_category": "Nom de la nouvelle catégorie",
        "editor.field.function": "Fonction :",
        "editor.general": "Général",
        "editor.field.description": "Description :",
        "editor.ph.description": "Courte description",
        "editor.field.context": "Contexte :",
        "editor.ph.context": "Contexte / arrière-plan pour ce prompt…",
        "editor.field.source": "Source :",
        "editor.ph.source": "Fichier source ou référence d'origine",
        "editor.field.tags": "Tags :",
        "editor.ph.tags": "Tags séparés par des virgules : code-review, finops, security",
        "editor.field.expected": "Attendu :",
        "editor.ph.expected": "Description du résultat attendu…",
        "editor.variants": "Variantes LLM",
        "editor.variant_active": "Variante active : {llm}",
        "editor.variant_added": "Variante ajoutée : {llm}",
        "editor.variant_removed": "Variante supprimée.",
        "editor.move_up": "Monter",
        "editor.move_down": "Descendre",
        "editor.variant_moved": "Ordre des variantes mis à jour.",
        "editor.unsaved_changes": "Modifications non sauvegardées",
        "editor.unsaved_changes_title": "Modifications non sauvegardées",
        "editor.unsaved_changes_discard": "Abandonner les modifications non sauvegardées ?",
        "editor.unsaved_variant_title": "Modifications non sauvegardées",
        "editor.unsaved_variant_body": "La variante active a été modifiée. Voulez-vous sauvegarder avant de changer ?",
        "editor.save_variant": "Sauvegarder",
        "editor.discard_variant": "Abandonner",
        "editor.cancel": "Annuler",
        "editor.add": "+ Ajouter",
        "editor.remove": "− Retirer",
        "editor.rename": "Renommer",
        "editor.variant_rename_hint": "Modifiez le nom de la variante puis enregistrez.",
        "editor.confirm_remove_variant": "Supprimer cette variante ? Cette action ne peut pas être annulée.",
        "editor.field.llm": "LLM :",
        "editor.field.prompt": "Prompt :",
        "editor.ph.prompt": "Texte du prompt pour ce LLM…",
        "editor.field.variant_name": "Nom de variante :",
        "editor.ph.variant_name": "Nom (optionnel, ex. Claude court)",
        "editor.error.duplicate_variant_name": "Deux variantes ne peuvent pas avoir le même nom.",
        "editor.name_compat.title": "Compatibilité des noms de variante",
        "editor.name_compat.body": "Les noms de variante non vides seront enregistrés dans le fichier. Les bibliothèques contenant des noms de variante peuvent ne pas être lisibles par PromptForge 0.3.1. Continuer l'enregistrement ?",
        "editor.field.notes": "Notes :",
        "editor.ph.notes": "Notes sur cette variante (optionnel)",
        "editor.field.system_prompt": "System Prompt :",
        "editor.ph.system_prompt": "System prompt pour ce LLM (optionnel)",
        "editor.save": "Enregistrer",
        "editor.error.validation": "Validation",
        "editor.error.title_required": "Le titre est requis.",
        "editor.error.invalid_id": "ID invalide",
        "editor.error.duplicate_id": "ID déjà utilisé",
        "editor.error.duplicate_id_body": (
            "L'ID « {id} » est déjà utilisé par « {title} ».\n"
            "Le renommage a été annulé pour ne pas écraser l'autre prompt. "
            "Choisissez un autre ID, ou copiez ce prompt."
        ),
        "editor.confirm.overwrite": (
            "Un prompt avec l'ID « {id} » existe déjà.\n"
            "Écraser le prompt existant (avec sauvegarde) ?"
        ),
        "editor.error.enter_category": "Entrez un nom de nouvelle catégorie.",
        "editor.error.one_variant": "Au moins une variante LLM est requise.",
        "editor.error.one_variant_text": "Au moins une variante doit contenir du texte de prompt.",
        "editor.error.save": "Erreur de sauvegarde",
        "editor.info.all_llms": "Tous les LLM ajoutés",
        "editor.info.all_llms_body": "Tous les LLM ont déjà une variante.",
        "editor.error.duplicate_llm": "LLM en double",
        "editor.error.duplicate_llm_body": "Le LLM « {llm} » existe déjà.",
    },
    "en": {
        "app.title": "PromptForge",
        "menu.data": "Data",
        "menu.import": "Import…",
        "menu.backup": "Backup…",
        "menu.restore": "Restore…",
        "menu.add_example": "Add an example",
        "menu.validate": "Validate library",
        "menu.preferences": "Preferences",
        "prefs.title": "Preferences",
        "prefs.theme": "Theme",
        "prefs.theme.dark": "Dark",
        "prefs.theme.light": "Light",
        "prefs.language": "Language",
        "prefs.restart": "Preference saved. Restart the application to apply it.",
        "about.title": "About PromptForge",
        "about.description": "Local-first prompt library with data-integrity safeguards.",
        "about.support_title": "Support PromptForge",
        "about.support_text": "PromptForge Community is free and built for the community. If this tool is useful to you, you can support its development and continuity.",
        "about.support_note": "Support is entirely optional. All features remain free.",
        "about.support_link": "Support on Ko-fi",
        "action.new_prompt": "+ New Prompt",
        "action.new_prompt.ctrln": "Create a prompt (Ctrl+N)",
        "onboarding.empty": (
            "Welcome — your library is empty (that's normal). "
            "Create your first prompt, import a library (Data ▸ Import), "
            "and back up (Data ▸ Backup)."
        ),
        "validate.ok": "Library valid: no load errors.",
        "validate.errors": "problem(s) detected (not hidden)",
        "save.error": "Save error",
        "restore.confirm": "Confirm restoration",
        "import.error": "Import error, nothing was written",
        "example.added": "Original example added (removable, no private data).",
        "header.new_prompt": "+ New Prompt",
        "header.new_prompt.tip": 'Create a new prompt (Ctrl+N)',
        "header.data.tip": 'Import, backup, restore, validate',
        "preview.generate.tip": "Generate prompt with variables",
        "preview.edit.tip": "Edit this prompt (Ctrl+E)",
        "preview.copy.tip": "Copy prompt text to clipboard",
        "preview.fav.tip": "Toggle favorite",
        "preview.export.tip": "Export this prompt to a file",
        "generator.suggest.tip": "Auto-detect category & function from description",
        "generator.options.tip": "Show/hide assisted options",
        "generator.task.tip": "Type of work requested (multiple choices allowed)",
        "generator.format.tip": "Desired output format",
        "generator.detail.tip": "Level of detail in the response",
        "generator.audience.tip": "Target audience for the response",
        "generator.constraints.tip": "Constraints to apply (multiple choices allowed)",
        "generator.clear_checks.tip": "Uncheck assisted checkboxes (dropdown selections are kept)",
        "generator.reset.tip": "Reset all assisted options (free text is preserved)",
        "header.data": "Data",
        "filter.llm": "LLM:",
        "filter.function": "Function:",
        "filter.category": "Category:",
        "filter.all_llms": "All LLMs",
        "filter.all_functions": "All Functions",
        "filter.all_categories": "All Categories",
        "search.placeholder": "Search prompts...",
        "tags.placeholder": "Filter by tags (comma)...",
        "center.prompts": "Prompts",
        "preview.variables": "Variables",
        "preview.no_variables": "No variables required",
        "sidebar.all_prompts": 'All prompts  ({count})',
        "preview.placeholder": 'Prompt content will appear here…',
        "preview.tab": 'Preview',
        "generator.tab": 'Generator',
        "generator.preview_placeholder": 'Generated prompt will appear here...',
        "status.load_errors": '⚠ {count} load error(s)',
        "status.showing": 'showing {visible}',
        "status.prompts": "{count} prompts",
        "status.variants": "{count} variants",
        "status.categories": "{count} categories",
        "status.llms": "{count} LLMs",
        "dialog.file.all": 'All files (*)',
        "dialog.file.manifest_json": 'Manifest (*.json);;All files (*)',
        "dialog.file.import": 'PromptForge (*.md *.json);;Markdown (*.md);;Native JSON (*.json);;All files (*)',
        "preview.var_placeholder": "Enter {var}...",
        "preview.generate": "Generate",
        "preview.edit": "Edit",
        "preview.copy": "Copy",
        "preview.copy_prompt": "Copy prompt",
        "preview.copy_all": "Copy all",
        "preview.copied": "Copied",
        "preview.favorite": "\u2606 Favorite",
        "preview.unfavorite": "\u2605 Unfavorite",
        "preview.export": "Export",
        "preview.bulk_export": "Bulk Export",
        "preview.system_prompt": "System prompt",
        "preview.prompt": "Prompt",
        "preview.notes": "Notes",
        "preview.empty_title": "Select a prompt",
        "preview.empty_hint": "Choose a prompt from the list, or create a new one.",
        "preview.empty_library": "Your library is empty.\nClick \"+ New\" to create your first prompt.",
        "preview.no_results": "No prompts match the current filters.\nCtrl+N new \u00b7 Ctrl+Shift+K clear search.",
        "preview.no_system_prompt": "No system prompt defined.",
        "preview.no_notes": "No notes.",
        "generator.desc_label": "Describe what you want the prompt to do:",
        "generator.placeholder": "e.g. Audit a Django REST API for security vulnerabilities...",
        "generator.level": "Level:",
        "generator.category": "Category:",
        "generator.function": "Function:",
        "generator.llm": "LLM:",
        "generator.auto_suggest": "Auto-Suggest",
        "generator.generate": "Generate Prompt",
        "generator.save": "Save to Library",
        "generator.saved": "Saved!",
        "status.ready": "Ready",
        "lang.current": "Current language",
        "data.location": "Your data is stored in {path}.",
        "import.title": "Import",
        "import.done": "Imported: {count} item(s).\n{items}",
        "import.collision_note": "A collision would be refused; no existing data was overwritten.",
        "import.error.title": "Import error",
        "import.refused": "Import refused, nothing was written:\n{error}",
        "backup.dir_title": "Backup folder",
        "backup.title": "Backup",
        "backup.name_label": "Backup name (optional):",
        "backup.done.title": "Backup",
        "backup.done": "Backup created:\n{path}\n(SHA-256 hashes + favorites.)",
        "backup.error.title": "Backup error",
        "restore.pick_title": "Restore — choose manifest.json",
        "restore.dir_title": "Destination folder (must allow a new subfolder)",
        "restore.confirm.title": "Confirm restoration",
        "restore.confirm.body": (
            "Restore backup:\n{backup}\n\nto (new folder):\n{target}\n\n"
            "Restore stages then verifies before switching; no existing data is deleted.\n"
            "Confirm?"
        ),
        "restore.done.title": "Restore",
        "restore.done": "Verified restore:\n{path}",
        "restore.error.title": "Restore error",
        "restore.failed": "Failed, nothing was lost:\n{error}",
        "validate.title": "Validation",
        "validate.error_title": "Validation — errors",
        "validate.error_body": "{count} problem(s) detected (not hidden):\n{errors}",
        "validate.more": "\n…",
        "validate.ok_body": (
            "Library valid: {count} prompt(s), no load errors.\n"
            "This does not prove a physical Windows restore."
        ),
        "validate.failed": "Cannot validate: {error}",
        "example.name": "PromptForge example (removable)",
        "example.description": "Optional original example; removable; separate from your data.",
        "example.expected": "A clear and structured result.",
        "example.prompt": "Write a clear and structured summary of {{SUJET}} in English.",
        "example.notes": "Removable original example.",
        "example.added.title": "Example added",
        "example.added.body": "Original example added (removable, no private data).",
        "example.error.title": "Example",
        "example.error_body": "Not added (collision/error), nothing was overwritten: {error}",
        "example.error": "Not added: {error}",
        "menu.edit": "Edit",
        "menu.duplicate": "Duplicate",
        "menu.delete": "Delete",
        "menu.toggle_favorite": "Toggle Favorite",
        "menu.open_folder": "Open Containing Folder",
        "delete.title": "Delete Prompt",
        "delete.body": "Delete '{title}'?\nA backup copy is kept in the backups folder.",
        "delete.error.title": "Delete Error",
        "export.nothing.title": "Nothing to Export",
        "export.nothing.body": "No prompts match the current filters.",
        "export.dir_title": "Export all prompts to...",
        "export.done.title": "Export Complete",
        "export.done.body": "Exported {count} prompt file(s) to:\n{path}",
        "export.error.title": "Export Error",
        "export.save_title": "Export Prompt",
        "export.done_short": "Exported!",
        "duplicate.error.title": "Duplicate Error",
        "status.deleted": "Prompt deleted: {id}",
        "generation.input.title": "Input Needed",
        "generation.input.body": "Please describe what you want the prompt to do.",
        "generation.error.title": "Generation Error",
        "status.generated": "Generated prompt ready",
        "status.unresolved": "Unresolved variables: {vars}",
        "copy.done": "Copied!",
        "open_folder.error.title": "Open Folder",
        "open_folder.unsafe": "Unsafe prompt path; cannot open folder.",
        "editor.title.edit": "Edit Prompt",
        "editor.title.new": "New Prompt",
        "editor.metadata": "Metadata",
        "editor.field.title": "Title:",
        "editor.ph.title": "Prompt title (e.g. Code Review — FinOps)",
        "editor.field.id": "ID:",
        "editor.ph.id": "Auto-generated ID (e.g. code_review_finops)",
        "editor.field.category": "Category:",
        "editor.new_category": "New Category...",
        "editor.ph.new_category": "New category name",
        "editor.field.function": "Function:",
        "editor.general": "General",
        "editor.field.description": "Description:",
        "editor.ph.description": "Short description",
        "editor.field.context": "Context:",
        "editor.ph.context": "Context / background for this prompt...",
        "editor.field.source": "Source:",
        "editor.ph.source": "Original source file or reference",
        "editor.field.tags": "Tags:",
        "editor.ph.tags": "Comma-separated tags: code-review, finops, security",
        "editor.field.expected": "Expected:",
        "editor.ph.expected": "Expected result description...",
        "editor.variants": "LLM Variants",
        "editor.variant_active": "Active variant: {llm}",
        "editor.variant_added": "Variant added: {llm}",
        "editor.variant_removed": "Variant removed.",
        "editor.move_up": "Move up",
        "editor.move_down": "Move down",
        "editor.variant_moved": "Variant order updated.",
        "editor.unsaved_changes": "Unsaved changes",
        "editor.unsaved_changes_title": "Unsaved changes",
        "editor.unsaved_changes_discard": "Discard unsaved changes?",
        "editor.unsaved_variant_title": "Unsaved changes",
        "editor.unsaved_variant_body": "The active variant was modified. Save before switching variants?",
        "editor.save_variant": "Save",
        "editor.discard_variant": "Discard",
        "editor.cancel": "Cancel",
        "editor.add": "+ Add",
        "editor.remove": "− Remove",
        "editor.rename": "Rename",
        "editor.variant_rename_hint": "Edit the variant name, then save.",
        "editor.confirm_remove_variant": "Remove this variant? This action cannot be undone.",
        "editor.field.llm": "LLM:",
        "editor.field.prompt": "Prompt:",
        "editor.ph.prompt": "Prompt text for this LLM...",
        "editor.field.variant_name": "Variant name:",
        "editor.ph.variant_name": "Name (optional, e.g. Claude short)",
        "editor.error.duplicate_variant_name": "Two variants cannot have the same name.",
        "editor.name_compat.title": "Variant name compatibility",
        "editor.name_compat.body": "Non-empty variant names will be saved in the file. Libraries containing variant names may not be readable by PromptForge 0.3.1. Continue saving?",
        "editor.field.notes": "Notes:",
        "editor.ph.notes": "Notes about this variant (optional)",
        "editor.field.system_prompt": "System Prompt:",
        "editor.ph.system_prompt": "System prompt for this LLM (optional)",
        "editor.save": "Save",
        "editor.error.validation": "Validation",
        "editor.error.title_required": "Title is required.",
        "editor.error.invalid_id": "Invalid ID",
        "editor.error.duplicate_id": "Duplicate ID",
        "editor.error.duplicate_id_body": (
            "ID '{id}' is already used by '{title}'.\n"
            "The rename was cancelled so that the other prompt is not "
            "overwritten. Choose a different ID, or copy this prompt instead."
        ),
        "editor.confirm.overwrite": (
            "A prompt with ID '{id}' already exists.\n"
            "Overwrite existing prompt (with backup)?"
        ),
        "editor.error.enter_category": "Enter a new category name.",
        "editor.error.one_variant": "At least one LLM variant is required.",
        "editor.error.one_variant_text": "At least one variant must contain prompt text.",
        "editor.error.save": "Save Error",
        "editor.info.all_llms": "All LLMs added",
        "editor.info.all_llms_body": "All LLMs already have variants.",
        "editor.error.duplicate_llm": "Duplicate LLM",
        "editor.error.duplicate_llm_body": "LLM '{llm}' already exists.",
    },
}


def _pref_file() -> Path:
    from promptforge.core.paths import user_config_dir
    base = os.environ.get("PROMPTFORGE_CONFIG_DIR") or str(user_config_dir())
    return Path(base) / "language.json"


_CACHED_LANGUAGE: str | None = None


def _state_module():
    """Return canonical i18n module so reloads/stale refs share one cache."""
    mod = sys.modules.get("promptforge.i18n")
    return mod if mod is not None else sys.modules.get(__name__)


def _read_language_from_disk() -> str:
    f = _pref_file()
    try:
        if f.is_file():
            data = json.loads(f.read_text(encoding="utf-8"))
            lang = str(data.get("language", "")).lower() if isinstance(data, dict) else ""
            return lang if lang in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return DEFAULT_LANGUAGE
    return DEFAULT_LANGUAGE


def get_language() -> str:
    """Current language; unknown/missing/invalid falls back to DEFAULT_LANGUAGE."""
    global _CACHED_LANGUAGE
    mod = _state_module()
    cached = getattr(mod, "_CACHED_LANGUAGE", None) if mod is not None else _CACHED_LANGUAGE
    if cached is None:
        cached = _read_language_from_disk()
        if mod is not None:
            mod._CACHED_LANGUAGE = cached
        _CACHED_LANGUAGE = cached
    return cached


def reload_language() -> str:
    """Reload language preference from disk (used by tests/startup)."""
    global _CACHED_LANGUAGE
    mod = _state_module()
    lang = _read_language_from_disk()
    if mod is not None:
        mod._CACHED_LANGUAGE = lang
    _CACHED_LANGUAGE = lang
    return lang


def set_language(lang: str, *, apply_runtime: bool = True) -> str:
    """Persist a supported language; unknown -> DEFAULT_LANGUAGE. Returns effective.

    When apply_runtime is False, the preference is saved for next launch but the
    current process keeps using the already-cached language (prevents mixed UI).
    """
    global _CACHED_LANGUAGE
    lang = (lang or "").strip().lower()
    effective = lang if lang in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    f = _pref_file()
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f".{f.name}.tmp")
        tmp.write_text(json.dumps({"language": effective}, indent=2), encoding="utf-8")
        os.replace(tmp, f)
    except OSError:
        # preference is best-effort; never block app on pref write
        pass
    if apply_runtime:
        mod = _state_module()
        if mod is not None:
            mod._CACHED_LANGUAGE = effective
        _CACHED_LANGUAGE = effective
    return effective


def t(key: str, lang: str | None = None) -> str:
    """Translate `key`; missing key returns the key; unknown lang -> default."""
    language = (lang or get_language())
    if language not in SUPPORTED_LANGUAGES:
        language = DEFAULT_LANGUAGE
    cat = _CATALOG.get(language, _CATALOG[DEFAULT_LANGUAGE])
    if key in cat:
        return cat[key]
    # safe fallback to default language, then to key itself (no crash)
    return _CATALOG[DEFAULT_LANGUAGE].get(key, key)
