"""Tests for GitHub URL parsing."""

from skillsmp_cli.core.github import GitHubRepo, is_github_url, parse_github_url


class TestParseGitHubUrl:
    def test_simple_repo(self) -> None:
        result = parse_github_url("https://github.com/owner/repo")
        assert result is not None
        assert result.owner == "owner"
        assert result.repo == "repo"
        assert result.branch == "main"
        assert result.path == ""

    def test_repo_with_branch(self) -> None:
        result = parse_github_url("https://github.com/owner/repo/tree/develop")
        assert result is not None
        assert result.branch == "develop"

    def test_repo_with_branch_and_path(self) -> None:
        result = parse_github_url(
            "https://github.com/owner/repo/tree/main/skills/my-skill"
        )
        assert result is not None
        assert result.owner == "owner"
        assert result.repo == "repo"
        assert result.branch == "main"
        assert result.path == "skills/my-skill"

    def test_invalid_url(self) -> None:
        assert parse_github_url("https://example.com/foo") is None
        assert parse_github_url("not a url") is None

    def test_full_name(self) -> None:
        result = parse_github_url("https://github.com/org/project")
        assert result is not None
        assert result.full_name == "org/project"

    def test_skill_name_from_repo(self) -> None:
        result = parse_github_url("https://github.com/org/my-skill")
        assert result is not None
        assert result.skill_name == "my-skill"

    def test_skill_name_from_path(self) -> None:
        result = parse_github_url(
            "https://github.com/org/repo/tree/main/skills/cool-skill"
        )
        assert result is not None
        assert result.skill_name == "cool-skill"

    def test_skill_md_url(self) -> None:
        repo = GitHubRepo(owner="org", repo="skill", branch="main", path="")
        assert repo.skill_md_url == (
            "https://raw.githubusercontent.com/org/skill/main/SKILL.md"
        )

    def test_skill_md_url_with_path(self) -> None:
        repo = GitHubRepo(owner="org", repo="repo", branch="main", path="skills/x")
        assert repo.skill_md_url == (
            "https://raw.githubusercontent.com/org/repo/main/skills/x/SKILL.md"
        )


class TestIsGitHubUrl:
    def test_https(self) -> None:
        assert is_github_url("https://github.com/owner/repo") is True

    def test_http(self) -> None:
        assert is_github_url("http://github.com/owner/repo") is True

    def test_not_github(self) -> None:
        assert is_github_url("/local/path") is False
        assert is_github_url("https://gitlab.com/owner/repo") is False
