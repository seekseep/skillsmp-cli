"""Translation loader and message formatter."""

from __future__ import annotations

import json
import locale
from pathlib import Path
from typing import Any

SUPPORTED_LANGUAGES = ("en", "ja", "zh", "ko", "fr", "es")
DEFAULT_LANGUAGE = "en"

_LOCALES_DIR = Path(__file__).parent.parent / "locales"
_current_language: str = DEFAULT_LANGUAGE
_translations: dict[str, dict[str, str]] = {}


def _load_language(lang: str) -> dict[str, str]:
    """Load translation file for a language."""
    if lang in _translations:
        return _translations[lang]

    path = _LOCALES_DIR / f"{lang}.json"
    if not path.exists():
        return {}

    with open(path, encoding="utf-8") as f:
        data: dict[str, str] = json.load(f)
    _translations[lang] = data
    return data


def detect_system_language() -> str:
    """Detect language from OS locale."""
    try:
        loc = locale.getlocale()[0] or ""
    except ValueError:
        loc = ""

    lang_code = loc.split("_")[0].lower() if loc else ""
    if lang_code in SUPPORTED_LANGUAGES:
        return lang_code
    return DEFAULT_LANGUAGE


def set_language(lang: str) -> None:
    """Set the current language."""
    global _current_language
    _current_language = lang if lang in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE


def get_language() -> str:
    """Get the current language."""
    return _current_language


def t(msg_key: str, **kwargs: Any) -> str:
    """Translate a message key with optional formatting parameters.

    Falls back to English if the key is not found in the current language.
    """
    messages = _load_language(_current_language)
    text = messages.get(msg_key)

    if text is None:
        fallback = _load_language(DEFAULT_LANGUAGE)
        text = fallback.get(msg_key, msg_key)

    if kwargs:
        try:
            return text.format(**kwargs)
        except KeyError:
            return text
    return text


def get_translator(lang: str | None = None) -> type[_Translator]:
    """Get a translator class for use in Typer help text."""
    if lang:
        set_language(lang)
    return _Translator


class _Translator:
    """Helper for lazy translation in Typer decorators."""

    @staticmethod
    def t(msg_key: str, **kwargs: Any) -> str:
        return t(msg_key, **kwargs)
