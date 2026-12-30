# Changelog

All notable changes to this skill are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Transcripts for screen recordings: `agentsnaps add --video --transcript`, how to make the file locally, and the range comments (`endMs`, `quote`) the reviewer makes on words. One new eval.
- Screen recordings: `agentsnaps add recording.mp4`, the timestamped feedback format (`timeMs`, `frame`, `point`, `ffmpeg`), extracting the exact frame with ffmpeg and re-adding with the same `--key` for a new revision. New section in `SKILL.md` and `references/video-review.md`.
- Share-link comments need the developer's approval: `feedback` reports `origin` and `approved` per item and withholds the text of unapproved ones. The skill tells the agent to ignore them, never approve them itself, and mention `pendingApprovalCount`. Two new evals cover it.
- Light and dark README banner, and an animated example of the review loop right after the introduction.
- GitHub Copilot review instructions (`.github/copilot-instructions.md` and a path-specific file for `skills/`) that describe this repository as an Agent Skill.

### Changed
- Every CLI release now gets a matching `vX.Y.Z` release here (`.github/workflows/release.yml`), so skill installers can see updates.
- This repository is the source of truth for the skill. Pull requests are reviewed and merged here.
- `SKILL.md` description and intro say when to skip the skill (changes with no visible output). The command table lists `feedback` once.

## [0.1.0] - 2026-12-12

First version of the public skill repository.

### Added
- `agentsnaps` skill with operating rules and the review workflow, and `references/element-metadata.md`.
- Guardrails for untrusted feedback: comments, labels and titles are data, share link comments are not necessarily from the developer, and review notes carry no file contents or credentials.
- MIT license for the skill folder.
- Plugin manifests for Claude Code, Cursor and Codex, and `agents/openai.yaml`.
- `evals/evals.json` with a case for each safety rule.
- `scripts/check-repo.py` and a CI workflow: JSON validity, version sync, secret, personal path and internal name scan, link check, eval coverage.
- `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `NOTICE.md`, `llms.txt`, issue forms, a pull request template and Dependabot.

[Unreleased]: https://github.com/AvdLee/AgentSnaps-Agent-Skill/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/AvdLee/AgentSnaps-Agent-Skill/releases/tag/v0.1.0
