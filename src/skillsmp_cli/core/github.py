"""GitHub URL parsing and content fetching."""

from __future__ import annotations

import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

import httpx

from skillsmp_cli.i18n import t

_GITHUB_URL_PATTERN = re.compile(
    r"https?://github\.com/(?P<owner>[^/]+)/(?P<repo>[^/]+)(?:/tree/(?P<branch>[^/]+)(?:/(?P<path>.+))?)?"
)

RAW_CONTENT_BASE = "https://raw.githubusercontent.com"


@dataclass
class GitHubRepo:
    """Parsed GitHub repository information."""

    owner: str
    repo: str
    branch: str
    path: str

    @property
    def full_name(self) -> str:
        return f"{self.owner}/{self.repo}"

    @property
    def skill_md_url(self) -> str:
        prefix = f"{self.path}/" if self.path else ""
        return f"{RAW_CONTENT_BASE}/{self.owner}/{self.repo}/{self.branch}/{prefix}SKILL.md"

    @property
    def skill_name(self) -> str:
        if self.path:
            return self.path.rstrip("/").split("/")[-1]
        return self.repo


def parse_github_url(url: str) -> GitHubRepo | None:
    """Parse a GitHub URL into its components.

    Supports formats:
        https://github.com/owner/repo
        https://github.com/owner/repo/tree/branch
        https://github.com/owner/repo/tree/branch/path/to/dir
    """
    match = _GITHUB_URL_PATTERN.match(url)
    if not match:
        return None

    return GitHubRepo(
        owner=match.group("owner"),
        repo=match.group("repo"),
        branch=match.group("branch") or "main",
        path=match.group("path") or "",
    )


def is_github_url(source: str) -> bool:
    """Check if a source string is a GitHub URL."""
    return source.startswith("https://github.com/") or source.startswith("http://github.com/")


def fetch_skill_md(repo: GitHubRepo) -> str | None:
    """Fetch SKILL.md content from a GitHub repository."""
    url = repo.skill_md_url
    try:
        response = httpx.get(url, follow_redirects=True, timeout=30)
        if response.status_code == 200:
            return response.text
        if response.status_code == 404:
            # Try with master branch if main fails
            if repo.branch == "main":
                repo_master = GitHubRepo(
                    owner=repo.owner,
                    repo=repo.repo,
                    branch="master",
                    path=repo.path,
                )
                return fetch_skill_md(repo_master)
            return None
        if response.status_code == 403:
            raise RuntimeError(t("github.rate_limited"))
        return None
    except httpx.HTTPError as e:
        raise RuntimeError(t("github.fetch_error", error=str(e))) from e


def download_skill_to_temp(repo: GitHubRepo) -> Path | None:
    """Download SKILL.md to a temporary directory and return the path."""
    content = fetch_skill_md(repo)
    if content is None:
        return None

    tmp_dir = Path(tempfile.mkdtemp(prefix="skillsmp_"))
    skill_path = tmp_dir / "SKILL.md"
    skill_path.write_text(content, encoding="utf-8")
    return tmp_dir
