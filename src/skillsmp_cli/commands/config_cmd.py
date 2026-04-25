"""Config command: manage CLI configuration."""

from __future__ import annotations

import typer
from rich.console import Console

from skillsmp_cli.core.config import VALID_KEYS, get_config, set_config
from skillsmp_cli.i18n import t

console = Console()


def run_config_set(key: str, value: str) -> None:
    """Set a configuration value."""
    if key not in VALID_KEYS:
        console.print(f"[red]{t('config.invalid_key', key=key)}[/red]")
        console.print(f"[dim]{t('config.valid_keys', keys=', '.join(sorted(VALID_KEYS)))}[/dim]")
        raise typer.Exit(1)

    set_config(key, value)
    console.print(f"[green]{t('config.set.success', key=key, value=value)}[/green]")


def run_config_get(key: str) -> None:
    """Get a configuration value."""
    if key not in VALID_KEYS:
        console.print(f"[red]{t('config.invalid_key', key=key)}[/red]")
        console.print(f"[dim]{t('config.valid_keys', keys=', '.join(sorted(VALID_KEYS)))}[/dim]")
        raise typer.Exit(1)

    value = get_config(key)
    if value is not None:
        console.print(t("config.get.result", key=key, value=value))
    else:
        console.print(f"[dim]{t('config.get.not_set', key=key)}[/dim]")
