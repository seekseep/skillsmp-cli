"""Tests for internationalization."""

import json

import pytest

from skillsmp_cli.i18n.loader import (
    _LOCALES_DIR,
    SUPPORTED_LANGUAGES,
    set_language,
    t,
)


def _load_locale(lang: str) -> dict[str, str]:
    path = _LOCALES_DIR / f"{lang}.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class TestLocaleFilesExist:
    @pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
    def test_locale_file_exists(self, lang: str) -> None:
        path = _LOCALES_DIR / f"{lang}.json"
        assert path.exists(), f"Missing locale file: {path}"

    @pytest.mark.parametrize("lang", SUPPORTED_LANGUAGES)
    def test_locale_file_is_valid_json(self, lang: str) -> None:
        path = _LOCALES_DIR / f"{lang}.json"
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        assert isinstance(data, dict)


class TestLocaleKeyConsistency:
    def test_all_languages_have_same_keys(self) -> None:
        """All locale files must have the same set of keys as English."""
        en_keys = set(_load_locale("en").keys())

        for lang in SUPPORTED_LANGUAGES:
            if lang == "en":
                continue
            lang_keys = set(_load_locale(lang).keys())
            missing = en_keys - lang_keys
            extra = lang_keys - en_keys
            assert not missing, f"{lang} is missing keys: {missing}"
            assert not extra, f"{lang} has extra keys: {extra}"


class TestTranslation:
    def test_english_translation(self) -> None:
        set_language("en")
        assert t("install.cancelled") == "Installation cancelled."

    def test_japanese_translation(self) -> None:
        set_language("ja")
        assert t("install.cancelled") == "インストールをキャンセルしました。"

    def test_chinese_translation(self) -> None:
        set_language("zh")
        assert t("install.cancelled") == "安装已取消。"

    def test_korean_translation(self) -> None:
        set_language("ko")
        assert t("install.cancelled") == "설치가 취소되었습니다."

    def test_french_translation(self) -> None:
        set_language("fr")
        assert t("install.cancelled") == "Installation annulée."

    def test_spanish_translation(self) -> None:
        set_language("es")
        assert t("install.cancelled") == "Instalación cancelada."

    def test_fallback_to_english(self) -> None:
        set_language("ja")
        # Non-existent key should return the key itself (via en fallback)
        result = t("nonexistent.key")
        assert result == "nonexistent.key"

    def test_format_parameters(self) -> None:
        set_language("en")
        result = t("install.success", name="my-skill", target="claude")
        assert "my-skill" in result
        assert "claude" in result

    def test_language_switching(self) -> None:
        set_language("en")
        en = t("install.cancelled")
        set_language("ja")
        ja = t("install.cancelled")
        assert en != ja
