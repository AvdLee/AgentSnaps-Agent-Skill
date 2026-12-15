# Contributing to the AgentSnaps Agent Skill

Thanks for helping. The skill is only as good as its accuracy: a wrong command or flag makes an agent do the wrong thing.

Issues and pull requests are both handled here. This is the public tracker for the CLI, the cloud service, the docs and the skill.

Read [AGENTS.md](AGENTS.md) first. It lists the hard rules (no secrets, no personal data, no internal infrastructure).

## What is in the skill

- `skills/agentsnaps/SKILL.md`: operating rules and the workflow.
- `skills/agentsnaps/references/`: one file per topic, loaded on demand.
- `evals/evals.json`: prompts and the behaviours expected from an agent using the skill.

## Workflow for a pull request

1. Branch from `main` and keep the change focused.
2. Edit the reference that owns the topic. Update `SKILL.md` only when a rule or workflow step changes.
3. Check every command and flag against `agentsnaps <command> --help`.
4. Add or update an eval when you add or change a safety rule.
5. Run the repository checks. CI runs the same script:

   ```bash
   python3 scripts/check-repo.py
   ```

6. Add a line to `CHANGELOG.md` under "Unreleased".
7. Open a pull request with a short summary and how you checked it. The maintainer reviews and merges it here.

## Quality bar

- Short sentences, concrete steps, no filler.
- Keep `SKILL.md` operational. Move depth into a reference.
- Do not paste real tokens, share links, personal data or screenshots of private projects.

## Conduct

Follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security problems as described in [SECURITY.md](SECURITY.md), not in a public issue.
