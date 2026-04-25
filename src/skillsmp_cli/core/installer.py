"""Skill installation and management."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path


class Target(StrEnum):
    CLAUDE = "claude"
    CODEX = "codex"


def get_skills_dir(target: Target) -> Path:
    """Get the skills directory for a target."""
    home = Path.home()
    if target == Target.CLAUDE:
        return home / ".claude" / "skills"
    return home / ".codex" / "skills"


@dataclass
class InstalledSkill:
    """An installed skill."""

    name: str
    target: Target
    path: Path


def install_skill(
    source_dir: Path,
    name: str,
    target: Target,
    force: bool = False,
) -> Path:
    """Install a skill from a source directory.

    Copies SKILL.md (and any other files) to the target skills directory.

    Returns the installation path.
    Raises FileExistsError if skill already exists and force is False.
    """
    skills_dir = get_skills_dir(target)
    dest = skills_dir / name

    if dest.exists() and not force:
        raise FileExistsError(str(dest))

    if dest.exists():
        shutil.rmtree(dest)

    dest.mkdir(parents=True, exist_ok=True)

    # Copy all files from source
    for item in source_dir.iterdir():
        if item.is_file():
            shutil.copy2(item, dest / item.name)
        elif item.is_dir() and not item.name.startswith("."):
            shutil.copytree(item, dest / item.name)

    return dest


def list_installed_skills(target: Target | None = None) -> list[InstalledSkill]:
    """List installed skills."""
    skills: list[InstalledSkill] = []
    targets = [target] if target else [Target.CLAUDE, Target.CODEX]

    for t in targets:
        skills_dir = get_skills_dir(t)
        if not skills_dir.exists():
            continue
        for item in sorted(skills_dir.iterdir()):
            if item.is_dir() and (item / "SKILL.md").exists():
                skills.append(InstalledSkill(name=item.name, target=t, path=item))

    return skills


def uninstall_skill(name: str, target: Target) -> bool:
    """Uninstall a skill. Returns True if removed, False if not found."""
    skills_dir = get_skills_dir(target)
    dest = skills_dir / name

    if not dest.exists():
        return False

    shutil.rmtree(dest)
    return True
