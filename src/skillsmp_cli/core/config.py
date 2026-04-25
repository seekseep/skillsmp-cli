"""Configuration management."""

from __future__ import annotations

import json
from pathlib import Path

from platformdirs import user_config_dir

APP_NAME = "skillsmp"
VALID_KEYS = {"language"}

_config_cache: dict[str, str] | None = None


def get_config_dir() -> Path:
    """Get the configuration directory."""
    return Path(user_config_dir(APP_NAME))


def get_config_path() -> Path:
    """Get the configuration file path."""
    return get_config_dir() / "config.json"


def _load_config() -> dict[str, str]:
    """Load configuration from file."""
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    path = get_config_path()
    if not path.exists():
        _config_cache = {}
        return _config_cache

    with open(path, encoding="utf-8") as f:
        _config_cache = json.load(f)
    return _config_cache


def _save_config(config: dict[str, str]) -> None:
    """Save configuration to file."""
    global _config_cache
    path = get_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    _config_cache = config


def get_config(key: str) -> str | None:
    """Get a configuration value."""
    config = _load_config()
    return config.get(key)


def set_config(key: str, value: str) -> None:
    """Set a configuration value."""
    config = _load_config()
    config[key] = value
    _save_config(config)


def reset_cache() -> None:
    """Reset the configuration cache (useful for testing)."""
    global _config_cache
    _config_cache = None
