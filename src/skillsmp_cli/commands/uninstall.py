"""Uninstall command: remove an installed skill."""

from __future__ import annotations

import typer
from rich.console import Console

from skillsmp_cli.core.installer import Target, uninstall_skill
from skillsmp_cli.i18n import t

console = Console()


def run_uninstall(
    name: str,
    target: Target,
    yes: bool = False,
) -> None:
    """Uninstall a skill."""
    if not yes:
        confirm = typer.confirm(
            t("uninstall.confirm", name=name, target=target.value)
        )
        if not confirm:
            console.print(f"[dim]{t('uninstall.cancelled')}[/dim]")
            raise typer.Exit(0)

    removed = uninstall_skill(name, target)
    if removed:
        console.print(
            f"[green]{t('uninstall.success', name=name, target=target.value)}[/green]"
        )
    else:
        console.print(
            f"[red]{t('uninstall.not_found', name=name, target=target.value)}[/red]"
        )
        raise typer.Exit(1)
