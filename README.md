# skillsmp-cli

CLI tool for safely inspecting, installing, and managing Agent Skills from [SkillsMP](https://skillsmp.com) and GitHub.

## Motivation

Agent Skills are powerful, but installing them blindly can be risky.
skillsmp-cli was built to make skill adoption safer and more transparent.

## Features

- **Inspect before install** — Analyze `SKILL.md` for risks before installing
- **Risk detection** — Automatically flag skills that access API keys, secrets, or perform dangerous operations
- **Multi-target support** — Install to Claude Code (`~/.claude/skills/`) or Codex CLI (`~/.codex/skills/`)
- **Safe by default** — No auto-install; requires confirmation (or `--yes` flag)
- **No silent overwrites** — Existing skills are protected unless `--force` is specified
- **Internationalization** — CLI messages available in 6 languages (en, ja, zh, ko, fr, es)

## Example Output

```bash
$ skillsmp inspect https://github.com/owner/skill

✔ SKILL.md found
⚠ Risk Level: HIGH

Detected:
  - Uses subprocess execution
  - References environment variables

Recommendation:
  Review the repository before installing.
```

## Architecture

skillsmp-cli is designed with a safety-first architecture:

- **Inspector** — Parses `SKILL.md` and detects risky patterns
- **Installer** — Handles safe installation with overwrite protection
- **Target Resolver** — Determines correct install location for Claude / Codex
- **GitHub Fetcher** — Retrieves skills from remote repositories
- **i18n Layer** — Provides language abstraction via JSON-based translations

All operations go through an explicit inspection phase before installation.

## Security Philosophy

skillsmp-cli follows a **"trust but verify"** model:

- No skill is installed without inspection
- High-risk patterns are explicitly surfaced to the user
- No automatic execution of external scripts
- No implicit trust in third-party repositories

Users are always in control of what gets installed.

## Installation

```bash
pip install skillsmp-cli
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv pip install skillsmp-cli
```

## Quick Start

### Inspect a skill

```bash
# From GitHub
skillsmp inspect https://github.com/owner/skill-repo

# From a local directory
skillsmp inspect ./my-skill
```

### Install a skill

```bash
# Install to Claude Code (default)
skillsmp install https://github.com/owner/skill-repo

# Install to Codex CLI
skillsmp install https://github.com/owner/skill-repo --target codex

# Skip confirmation
skillsmp install ./my-skill --yes

# Overwrite an existing skill
skillsmp install ./my-skill --force --yes
```

### List installed skills

```bash
skillsmp list
skillsmp list --target claude
```

### Uninstall a skill

```bash
skillsmp uninstall my-skill --target claude
skillsmp uninstall my-skill --target codex --yes
```

## Risk Detection

Skills are analyzed for potential security risks:

| Level    | Description                                                          |
|----------|----------------------------------------------------------------------|
| `HIGH`   | Accesses API keys, secrets, credentials, or environment variables    |
| `MEDIUM` | Uses network requests, subprocess execution, or file system operations |
| `LOW`    | No significant risks detected                                        |

## Internationalization (i18n)

skillsmp-cli supports multiple languages, making it accessible to non-English speakers:

| Language | Code |
|----------|------|
| English  | `en` |
| 日本語   | `ja` |
| 简体中文 | `zh` |
| 한국어   | `ko` |
| Français | `fr` |
| Español  | `es` |

### Setting the language

```bash
# Per-command
skillsmp --lang ja inspect ./my-skill

# Save as default
skillsmp config set language ja
```

### Language resolution order

1. `--lang` command-line option
2. Saved configuration (`skillsmp config set language`)
3. OS locale auto-detection
4. English (fallback)

### Why i18n?

- Lowers the barrier for non-English-speaking developers
- Complements SkillsMP's multilingual web UI
- Extensible — add a new JSON file in `locales/` to support another language
- All translation keys are validated by tests to prevent missing messages

## Configuration

```bash
# Set default language
skillsmp config set language ja

# Check current value
skillsmp config get language
```

Configuration is stored in the OS-standard config directory (`~/.config/skillsmp/` on Linux/macOS).

## Development

```bash
# Clone and install
git clone https://github.com/seekseep/skillsmp-cli.git
cd skillsmp-cli
uv sync

# Run tests
uv run pytest

# Lint
uv run ruff check src/ tests/

# Type check
uv run mypy src/
```

## License

MIT
# skillsmp-cli
