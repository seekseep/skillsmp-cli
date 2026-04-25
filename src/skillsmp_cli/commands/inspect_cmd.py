"""Inspect command: analyze a skill before installation."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from skillsmp_cli.core.github import (
    download_skill_to_temp,
    is_github_url,
    parse_github_url,
)
from skillsmp_cli.core.skill import RiskLevel, SkillInspection, inspect_skill
from skillsmp_cli.i18n import t

console = Console()


def render_inspection(inspection: SkillInspection) -> None:
    """Render inspection results to the console."""
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Key", style="bold")
    table.add_column("Value")

    table.add_row(t("inspect.name"), inspection.name)
    table.add_row(t("inspect.source"), inspection.source)
    table.add_row(
        t("inspect.skill_md"),
        Text(t("inspect.found"), style="green")
        if inspection.has_skill_md
        else Text(t("inspect.not_found"), style="red"),
    )

    if inspection.has_skill_md:
        risk_style = {
            RiskLevel.HIGH: "bold red",
            RiskLevel.MEDIUM: "bold yellow",
            RiskLevel.LOW: "bold green",
        }[inspection.risk_level]
        table.add_row(
            t("inspect.risk_level"),
            Text(inspection.risk_level_display, style=risk_style),
        )

    console.print(Panel(table, title=t("inspect.header"), border_style="blue"))

    if inspection.findings:
        findings_table = Table(title=t("inspect.risk_details"))
        findings_table.add_column(t("inspect.risk_level"), style="bold")
        findings_table.add_column("Description")

        for finding in inspection.findings:
            level_style = {
                RiskLevel.HIGH: "red",
                RiskLevel.MEDIUM: "yellow",
                RiskLevel.LOW: "green",
            }[finding.level]
            findings_table.add_row(
                Text(finding.level.value, style=level_style),
                finding.description,
            )
        console.print(findings_table)
    else:
        console.print(f"[green]{t('inspect.no_issues')}[/green]")

    if inspection.content:
        preview = inspection.content[:2000]
        if len(inspection.content) > 2000:
            preview += "\n..."
        console.print(
            Panel(preview, title=t("inspect.content_preview"), border_style="dim")
        )


def run_inspect(source: str) -> SkillInspection:
    """Run inspection on a source (GitHub URL or local path)."""
    if is_github_url(source):
        repo = parse_github_url(source)
        if repo is None:
            console.print(f"[red]{t('github.invalid_url', url=source)}[/red]")
            raise typer.Exit(1)

        console.print(f"[dim]{t('github.fetching', url=source)}[/dim]")
        tmp_dir = download_skill_to_temp(repo)
        if tmp_dir is None:
            console.print(f"[red]{t('skill.no_skill_md', path=source)}[/red]")
            raise typer.Exit(1)

        return inspect_skill(name=repo.skill_name, source=source, path=tmp_dir)
    else:
        path = Path(source).resolve()
        if not path.is_dir():
            console.print(f"[red]{t('common.error', message=f'{source} is not a directory')}[/red]")
            raise typer.Exit(1)

        inspection = inspect_skill(name=path.name, source=str(path), path=path)
        if not inspection.has_skill_md:
            console.print(f"[red]{t('skill.no_skill_md', path=str(path))}[/red]")
            raise typer.Exit(1)
        return inspection
