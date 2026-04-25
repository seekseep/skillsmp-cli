"""Main CLI application entry point."""

from __future__ import annotations

from typing import Annotated

import typer

from skillsmp_cli.core.config import get_config
from skillsmp_cli.core.installer import Target
from skillsmp_cli.i18n.loader import (
    SUPPORTED_LANGUAGES,
    detect_system_language,
    set_language,
)

app = typer.Typer(
    name="skillsmp",
    help="CLI tool for safely inspecting, installing, and managing Agent Skills.",
    no_args_is_help=True,
)

config_app = typer.Typer(
    name="config",
    help="Manage configuration.",
    no_args_is_help=True,
)
app.add_typer(config_app, name="config")


def _resolve_language(lang: str | None) -> None:
    """Resolve and set the active language."""
    if lang and lang in SUPPORTED_LANGUAGES:
        set_language(lang)
        return

    saved = get_config("language")
    if saved and saved in SUPPORTED_LANGUAGES:
        set_language(saved)
        return

    set_language(detect_system_language())


@app.callback()
def main_callback(
    lang: Annotated[
        str | None,
        typer.Option("--lang", help="Language for CLI messages (en, ja, zh, ko, fr, es)."),
    ] = None,
) -> None:
    """Global callback to set language before any command."""
    _resolve_language(lang)


@app.command()
def inspect(
    source: Annotated[str, typer.Argument(help="GitHub URL or local directory path.")],
) -> None:
    """Inspect a skill from a GitHub URL or local directory."""
    from skillsmp_cli.commands.inspect_cmd import render_inspection, run_inspect

    inspection = run_inspect(source)
    render_inspection(inspection)


@app.command()
def install(
    source: Annotated[str, typer.Argument(help="GitHub URL or local directory path.")],
    target: Annotated[
        Target,
        typer.Option("--target", "-t", help="Installation target: 'claude' or 'codex'."),
    ] = Target.CLAUDE,
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Overwrite existing skill."),
    ] = False,
    yes: Annotated[
        bool,
        typer.Option("--yes", "-y", help="Skip confirmation prompt."),
    ] = False,
) -> None:
    """Install a skill from a GitHub URL or local directory."""
    from skillsmp_cli.commands.install import run_install

    run_install(source, target, force=force, yes=yes)


@app.command(name="list")
def list_skills(
    target: Annotated[
        Target | None,
        typer.Option("--target", "-t", help="Show skills for specific target only."),
    ] = None,
) -> None:
    """List installed skills."""
    from skillsmp_cli.commands.list_cmd import run_list

    run_list(target)


@app.command()
def uninstall(
    name: Annotated[str, typer.Argument(help="Name of the skill to uninstall.")],
    target: Annotated[
        Target,
        typer.Option("--target", "-t", help="Uninstall from specific target."),
    ] = Target.CLAUDE,
    yes: Annotated[
        bool,
        typer.Option("--yes", "-y", help="Skip confirmation prompt."),
    ] = False,
) -> None:
    """Uninstall a skill."""
    from skillsmp_cli.commands.uninstall import run_uninstall

    run_uninstall(name, target, yes=yes)


@config_app.command(name="set")
def config_set(
    key: Annotated[str, typer.Argument(help="Configuration key (e.g., 'language').")],
    value: Annotated[str, typer.Argument(help="Value to set.")],
) -> None:
    """Set a configuration value."""
    from skillsmp_cli.commands.config_cmd import run_config_set

    run_config_set(key, value)


@config_app.command(name="get")
def config_get(
    key: Annotated[str, typer.Argument(help="Configuration key (e.g., 'language').")],
) -> None:
    """Get a configuration value."""
    from skillsmp_cli.commands.config_cmd import run_config_get

    run_config_get(key)
