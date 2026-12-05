"""Tests for the minimal localization socle (no private data; isolated)."""
from __future__ import annotations

import json
import sys

sys.path.insert(0, "src")


def _reload():
    for mod in list(sys.modules):
        if mod == "promptforge.i18n":
            del sys.modules[mod]


def test_default_language_is_french(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    _reload()
    import promptforge.i18n as i18n
    assert i18n.get_language() == i18n.DEFAULT_LANGUAGE == "fr"
    assert i18n.t("menu.data") == "Données"


def test_supported_language_english(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    _reload()
    import promptforge.i18n as i18n
    i18n.set_language("en")
    assert i18n.get_language() == "en"
    assert i18n.t("menu.data") == "Data"


def test_unknown_language_falls_back(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    _reload()
    import promptforge.i18n as i18n
    assert i18n.set_language("xx-unknown") == i18n.DEFAULT_LANGUAGE
    assert i18n.t("menu.data", lang="xx-unknown") == i18n.t("menu.data", lang=i18n.DEFAULT_LANGUAGE)


def test_missing_key_returns_key_not_crash(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    _reload()
    import promptforge.i18n as i18n
    assert i18n.t("no.such.key") == "no.such.key"
    # missing in one language falls back to default then key
    assert i18n.t("no.such.key", lang="en") == "no.such.key"


def test_preference_persists_and_corrupt_is_safe(tmp_path, monkeypatch):
    cfg = tmp_path / "cfg"
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(cfg))
    _reload()
    import promptforge.i18n as i18n
    i18n.set_language("en")
    assert (cfg / "language.json").is_file()
    _reload()
    import promptforge.i18n as i18n2
    assert i18n2.get_language() == "en"
    # corrupt preference -> safe default, not crash
    (cfg / "language.json").write_text("{ not json", encoding="utf-8")
    _reload()
    import promptforge.i18n as i18n3
    assert i18n3.get_language() == i18n3.DEFAULT_LANGUAGE
    # invalid content type -> safe default
    (cfg / "language.json").write_text(json.dumps(["en"]), encoding="utf-8")
    _reload()
    import promptforge.i18n as i18n4
    assert i18n4.get_language() == i18n4.DEFAULT_LANGUAGE


def test_technical_tokens_not_translated(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    _reload()
    import promptforge.i18n as i18n
    i18n.set_language("en")
    # keys themselves are stable; no renaming of identifiers
    assert i18n.t("menu.data", lang="en") == "Data"


def test_cli_lang_sets_and_shows(tmp_path, monkeypatch):
    monkeypatch.setenv("PROMPTFORGE_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setenv("PROMPTFORGE_DATA_DIR", str(tmp_path / "data"))
    _reload()
    import promptforge.i18n as i18n
    from promptforge import cli

    monkeypatch.setattr(sys, "argv", ["promptforge", "lang", "en"])
    cli.main()
    assert i18n.get_language() == "en"

    monkeypatch.setattr(sys, "argv", ["promptforge", "lang"])
    cli.main()  # prints current language; must not raise

    monkeypatch.setattr(sys, "argv", ["promptforge", "lang", "fr"])
    cli.main()
    assert i18n.get_language() == "fr"


def test_new_catalog_keys_present_in_both_languages():
    _reload()
    import promptforge.i18n as i18n

    for key in ("header.new_prompt", "filter.all_llms", "preview.generate",
                "generator.save", "status.ready"):
        assert i18n.t(key, lang="fr") != key
        assert i18n.t(key, lang="en") != key
        assert i18n.t(key, lang="fr") != i18n.t(key, lang="en")
