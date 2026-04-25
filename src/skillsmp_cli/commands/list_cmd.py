"""List command: show installed skills."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from skillsmp_cli.core.installer import Target, list_installed_skills
from skillsmp_cli.i18n import t

console = Console()


def run_list(target: Target | None = None) -> None:
    """List installed skills."""
    skills = list_installed_skills(target)

    if not skills:
        console.print(f"[dim]{t('list.no_skills')}[/dim]")
        return

    table = Table(title=t("list.header"))
    table.add_column(t("list.target_label"), style="cyan")
    table.add_column(t("list.skill_name"), style="bold")
    table.add_column(t("list.path"), style="dim")

    for skill in skills:
        table.add_row(skill.target.value, skill.name, str(skill.path))

    console.print(table)
