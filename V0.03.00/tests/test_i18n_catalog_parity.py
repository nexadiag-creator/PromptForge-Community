from __future__ import annotations

from promptforge.i18n import _CATALOG


def test_catalog_fr_en_key_parity():
    fr = set(_CATALOG["fr"].keys())
    en = set(_CATALOG["en"].keys())
    assert fr == en, f"Missing in EN: {sorted(fr-en)} | Missing in FR: {sorted(en-fr)}"


def test_catalog_values_non_empty():
    for lang in ("fr", "en"):
        for k, v in _CATALOG[lang].items():
            assert isinstance(v, str)
            assert v.strip(), f"{lang}:{k} is empty"
