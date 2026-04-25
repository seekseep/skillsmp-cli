"""Tests for skill installation and management."""

from pathlib import Path
from unittest.mock import patch

import pytest

from skillsmp_cli.core.installer import (
    Target,
    install_skill,
    list_installed_skills,
    uninstall_skill,
)


@pytest.fixture()
def fake_home(tmp_path: Path) -> Path:
    """Create a fake home directory for testing."""
    return tmp_path


@pytest.fixture()
def skill_source(tmp_path: Path) -> Path:
    """Create a skill source directory."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "SKILL.md").write_text("# Test Skill")
    (source / "extra.txt").write_text("extra file")
    return source


class TestInstallSkill:
    def test_install_to_claude(self, fake_home: Path, skill_source: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            dest = install_skill(skill_source, "my-skill", Target.CLAUDE)
            assert dest.exists()
            assert (dest / "SKILL.md").read_text() == "# Test Skill"
            assert (dest / "extra.txt").read_text() == "extra file"
            assert ".claude/skills/my-skill" in str(dest)

    def test_install_to_codex(self, fake_home: Path, skill_source: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            dest = install_skill(skill_source, "my-skill", Target.CODEX)
            assert ".codex/skills/my-skill" in str(dest)

    def test_install_no_overwrite(self, fake_home: Path, skill_source: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            install_skill(skill_source, "my-skill", Target.CLAUDE)
            with pytest.raises(FileExistsError):
                install_skill(skill_source, "my-skill", Target.CLAUDE)

    def test_install_force_overwrite(self, fake_home: Path, skill_source: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            install_skill(skill_source, "my-skill", Target.CLAUDE)
            dest = install_skill(skill_source, "my-skill", Target.CLAUDE, force=True)
            assert (dest / "SKILL.md").exists()


class TestListInstalledSkills:
    def test_list_empty(self, fake_home: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            assert list_installed_skills() == []

    def test_list_installed(self, fake_home: Path, skill_source: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            install_skill(skill_source, "skill-a", Target.CLAUDE)
            install_skill(skill_source, "skill-b", Target.CODEX)

            all_skills = list_installed_skills()
            assert len(all_skills) == 2

            claude_only = list_installed_skills(Target.CLAUDE)
            assert len(claude_only) == 1
            assert claude_only[0].name == "skill-a"

    def test_list_skips_invalid_dirs(self, fake_home: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            # Create a directory without SKILL.md
            invalid = fake_home / ".claude" / "skills" / "not-a-skill"
            invalid.mkdir(parents=True)
            assert list_installed_skills(Target.CLAUDE) == []


class TestUninstallSkill:
    def test_uninstall_existing(self, fake_home: Path, skill_source: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            install_skill(skill_source, "my-skill", Target.CLAUDE)
            assert uninstall_skill("my-skill", Target.CLAUDE) is True
            assert list_installed_skills(Target.CLAUDE) == []

    def test_uninstall_nonexistent(self, fake_home: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=fake_home):
            assert uninstall_skill("nope", Target.CLAUDE) is False
