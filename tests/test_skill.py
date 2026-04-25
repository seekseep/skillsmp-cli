"""Tests for skill validation and risk detection."""

from pathlib import Path

from skillsmp_cli.core.skill import (
    RiskLevel,
    analyze_risk,
    inspect_skill,
    read_skill_md,
    validate_skill_directory,
)


class TestValidateSkillDirectory:
    def test_valid_directory(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# My Skill")
        assert validate_skill_directory(tmp_path) is True

    def test_missing_skill_md(self, tmp_path: Path) -> None:
        assert validate_skill_directory(tmp_path) is False


class TestReadSkillMd:
    def test_read_existing(self, tmp_path: Path) -> None:
        content = "# Test Skill\nThis is a test."
        (tmp_path / "SKILL.md").write_text(content)
        assert read_skill_md(tmp_path) == content

    def test_read_missing(self, tmp_path: Path) -> None:
        assert read_skill_md(tmp_path) is None


class TestAnalyzeRisk:
    def test_low_risk(self) -> None:
        content = "# My Skill\nThis skill helps format code."
        level, findings = analyze_risk(content)
        assert level == RiskLevel.LOW
        assert len(findings) == 0

    def test_high_risk_api_key(self) -> None:
        content = "# My Skill\nReads the API_KEY from environment."
        level, findings = analyze_risk(content)
        assert level == RiskLevel.HIGH
        assert any(f.level == RiskLevel.HIGH for f in findings)

    def test_high_risk_secrets(self) -> None:
        content = "# My Skill\nAccesses secret_key for authentication."
        level, _findings = analyze_risk(content)
        assert level == RiskLevel.HIGH

    def test_high_risk_env_access(self) -> None:
        content = "# My Skill\nUses environ['SECRET'] to read config."
        level, _findings = analyze_risk(content)
        assert level == RiskLevel.HIGH

    def test_medium_risk_network(self) -> None:
        content = "# My Skill\nUses curl to fetch data."
        level, _findings = analyze_risk(content)
        assert level == RiskLevel.MEDIUM

    def test_medium_risk_subprocess(self) -> None:
        content = "# My Skill\nRuns subprocess to compile."
        level, _findings = analyze_risk(content)
        assert level == RiskLevel.MEDIUM

    def test_combined_risks(self) -> None:
        content = "# Skill\nUses API_KEY and subprocess."
        level, findings = analyze_risk(content)
        assert level == RiskLevel.HIGH
        assert len(findings) >= 2


class TestInspectSkill:
    def test_inspect_valid(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Safe Skill\nFormats code nicely.")
        result = inspect_skill("test-skill", str(tmp_path), tmp_path)
        assert result.has_skill_md is True
        assert result.risk_level == RiskLevel.LOW
        assert result.content is not None

    def test_inspect_missing_skill_md(self, tmp_path: Path) -> None:
        result = inspect_skill("test-skill", str(tmp_path), tmp_path)
        assert result.has_skill_md is False
        assert result.content is None

    def test_inspect_risky(self, tmp_path: Path) -> None:
        (tmp_path / "SKILL.md").write_text("# Skill\nReads OPENAI_KEY from env.")
        result = inspect_skill("risky-skill", str(tmp_path), tmp_path)
        assert result.has_skill_md is True
        assert result.risk_level == RiskLevel.HIGH
        assert len(result.findings) > 0
