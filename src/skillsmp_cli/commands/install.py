"""Install command: install a skill after inspection."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from skillsmp_cli.commands.inspect_cmd import render_inspection, run_inspect
from skillsmp_cli.core.github import (
    download_skill_to_temp,
    is_github_url,
    parse_github_url,
)
from skillsmp_cli.core.installer import Target, get_skills_dir, install_skill
from skillsmp_cli.i18n import t

console = Console()


def run_install(
    source: str,
    target: Target,
    force: bool = False,
    yes: bool = False,
) -> None:
    """Install a skill from source to target."""
    console.print(f"[dim]{t('install.inspecting')}[/dim]")

    inspection = run_inspect(source)
    render_inspection(inspection)

    if not inspection.has_skill_md:
        console.print(f"[red]{t('skill.no_skill_md', path=source)}[/red]")
        raise typer.Exit(1)

    name = inspection.name

    # Check if already exists
    dest = get_skills_dir(target) / name
    if dest.exists() and not force:
        console.print(
            f"[yellow]{t('install.already_exists', name=name, path=str(dest))}[/yellow]"
        )
        raise typer.Exit(1)

    if dest.exists() and force:
        console.print(f"[yellow]{t('install.overwriting', name=name)}[/yellow]")

    # Confirm
    if not yes:
        confirm = typer.confirm(t("install.confirm"))
        if not confirm:
            console.print(f"[dim]{t('install.cancelled')}[/dim]")
            raise typer.Exit(0)

    # Resolve source directory
    if is_github_url(source):
        repo = parse_github_url(source)
        if repo is None:
            raise typer.Exit(1)
        source_dir = download_skill_to_temp(repo)
        if source_dir is None:
            raise typer.Exit(1)
    else:
        source_dir = Path(source).resolve()

    install_skill(source_dir, name, target, force=force)
    console.print(
        f"[green]{t('install.success', name=name, target=target.value)}[/green]"
    )
