"""Skill validation and risk detection."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from skillsmp_cli.i18n import t


class RiskLevel(StrEnum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


@dataclass
class RiskFinding:
    """A single risk finding from skill analysis."""

    level: RiskLevel
    pattern: str
    description: str


@dataclass
class SkillInspection:
    """Result of inspecting a skill."""

    name: str
    source: str
    has_skill_md: bool
    content: str | None = None
    risk_level: RiskLevel = RiskLevel.LOW
    findings: list[RiskFinding] = field(default_factory=list)

    @property
    def risk_level_display(self) -> str:
        mapping = {
            RiskLevel.HIGH: t("risk.high"),
            RiskLevel.MEDIUM: t("risk.medium"),
            RiskLevel.LOW: t("risk.low"),
        }
        return mapping[self.risk_level]


# Patterns that indicate HIGH risk (accessing secrets/API keys)
_HIGH_RISK_PATTERNS: list[tuple[str, str]] = [
    (r"(?i)(api[_-]?key|api[_-]?secret|api[_-]?token)", "References API keys or tokens"),
    (r"(?i)(secret[_-]?key|private[_-]?key)", "References secret or private keys"),
    (r"(?i)(password|passwd|credentials)", "References passwords or credentials"),
    (r"(?i)(\baws[_-]?access|\baws[_-]?secret)", "References AWS credentials"),
    (
        r"(?i)(openai[_-]?key|anthropic[_-]?key|openai[_-]?api|anthropic[_-]?api)",
        "References AI service API keys",
    ),
    (r"(?i)(\.env\b|dotenv|environ\[)", "Accesses environment variables directly"),
    (r"(?i)(keychain|keyring|vault)", "References credential storage"),
    (r"(?i)(ssh[_-]?key|id_rsa|id_ed25519)", "References SSH keys"),
    (r"(?i)(token\s*=|bearer\s+)", "Sets or uses bearer tokens"),
]

# Patterns that indicate MEDIUM risk (network/filesystem access)
_MEDIUM_RISK_PATTERNS: list[tuple[str, str]] = [
    (r"(?i)(curl|wget|fetch|httpx?\.get|requests\.)", "Uses network requests"),
    (r"(?i)(subprocess|os\.system|exec\(|eval\()", "Executes system commands"),
    (r"(?i)(open\(|write\(|shutil\.|pathlib)", "Performs file operations"),
    (r"(?i)(socket|urllib|aiohttp)", "Uses network libraries"),
    (r"(?i)(rm\s+-rf|rmdir|unlink)", "Deletes files or directories"),
    (r"(?i)(chmod|chown|sudo)", "Modifies file permissions"),
]


def validate_skill_directory(path: Path) -> bool:
    """Check if a directory contains SKILL.md."""
    return (path / "SKILL.md").exists()


def read_skill_md(path: Path) -> str | None:
    """Read SKILL.md content from a directory."""
    skill_file = path / "SKILL.md"
    if not skill_file.exists():
        return None
    return skill_file.read_text(encoding="utf-8")


def analyze_risk(content: str) -> tuple[RiskLevel, list[RiskFinding]]:
    """Analyze SKILL.md content for potential risks."""
    findings: list[RiskFinding] = []

    for pattern, description in _HIGH_RISK_PATTERNS:
        if re.search(pattern, content):
            findings.append(
                RiskFinding(
                    level=RiskLevel.HIGH,
                    pattern=pattern,
                    description=description,
                )
            )

    for pattern, description in _MEDIUM_RISK_PATTERNS:
        if re.search(pattern, content):
            findings.append(
                RiskFinding(
                    level=RiskLevel.MEDIUM,
                    pattern=pattern,
                    description=description,
                )
            )

    if any(f.level == RiskLevel.HIGH for f in findings):
        overall = RiskLevel.HIGH
    elif any(f.level == RiskLevel.MEDIUM for f in findings):
        overall = RiskLevel.MEDIUM
    else:
        overall = RiskLevel.LOW

    return overall, findings


def inspect_skill(name: str, source: str, path: Path) -> SkillInspection:
    """Inspect a skill directory and return analysis results."""
    has_skill_md = validate_skill_directory(path)
    content = read_skill_md(path) if has_skill_md else None

    if content is None:
        return SkillInspection(
            name=name,
            source=source,
            has_skill_md=False,
        )

    risk_level, findings = analyze_risk(content)

    return SkillInspection(
        name=name,
        source=source,
        has_skill_md=True,
        content=content,
        risk_level=risk_level,
        findings=findings,
    )
