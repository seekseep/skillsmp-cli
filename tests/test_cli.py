"""Tests for CLI commands."""

from pathlib import Path
from unittest.mock import patch

from typer.testing import CliRunner

from skillsmp_cli.main import app

runner = CliRunner()


class TestCLIHelp:
    def test_help(self) -> None:
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "skillsmp" in result.output.lower() or "skill" in result.output.lower()

    def test_install_help(self) -> None:
        result = runner.invoke(app, ["install", "--help"])
        assert result.exit_code == 0

    def test_inspect_help(self) -> None:
        result = runner.invoke(app, ["inspect", "--help"])
        assert result.exit_code == 0

    def test_list_help(self) -> None:
        result = runner.invoke(app, ["list", "--help"])
        assert result.exit_code == 0

    def test_uninstall_help(self) -> None:
        result = runner.invoke(app, ["uninstall", "--help"])
        assert result.exit_code == 0

    def test_config_help(self) -> None:
        result = runner.invoke(app, ["config", "--help"])
        assert result.exit_code == 0


class TestInspectCommand:
    def test_inspect_local_skill(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Test Skill\nA simple skill.")
        result = runner.invoke(app, ["inspect", str(tmp_path)])
        assert result.exit_code == 0
        assert "Test Skill" in result.output or "Found" in result.output

    def test_inspect_missing_skill_md(self, tmp_path: Path) -> None:
        result = runner.invoke(app, ["inspect", str(tmp_path)])
        assert result.exit_code == 1

    def test_inspect_risky_skill(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill\nReads API_KEY from environment.")
        result = runner.invoke(app, ["inspect", str(tmp_path)])
        assert result.exit_code == 0
        assert "HIGH" in result.output or "高" in result.output


class TestListCommand:
    def test_list_empty(self, tmp_path: Path) -> None:
        with patch("skillsmp_cli.core.installer.Path.home", return_value=tmp_path):
            result = runner.invoke(app, ["list"])
            assert result.exit_code == 0


class TestLangOption:
    def test_lang_ja(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Test Skill")
        result = runner.invoke(app, ["--lang", "ja", "inspect", str(tmp_path)])
        assert result.exit_code == 0
        # Should contain Japanese text
        assert "検査結果" in result.output or "検出" in result.output

    def test_lang_en(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Test Skill")
        result = runner.invoke(app, ["--lang", "en", "inspect", str(tmp_path)])
        assert result.exit_code == 0
        assert "Inspection Result" in result.output or "Found" in result.output
