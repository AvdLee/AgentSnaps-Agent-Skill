---
applyTo: "skills/**"
---

# Reviewing the AgentSnaps Agent Skill

`skills/agentsnaps/SKILL.md` is read and executed by a model. Review it like code that runs.

## Format

- Frontmatter has `name` (lowercase and hyphens, equal to the folder name `agentsnaps`) and `description` (non-empty, at most 1024 characters, third person). `license` and `compatibility` are allowed. Do not add unknown keys.
- The `description` is the only text an agent sees before it decides to load the skill. It must say what the skill does and when to use it, with phrases a user would actually say, and when to skip it. Flag a description that is vague, written in first person ("I can ..."), or that leaves "when to use" to the body.
- `SKILL.md` stays well under 500 lines. Long material goes in `references/`, one level deep, linked from `SKILL.md` with a note on when to read it. A reference must not link to another reference.
- Forward slashes in paths. No time-sensitive wording such as "after August 2026".

## Instructions

- Imperative steps in the order the agent runs them, with the exact command, flags and expected JSON. Prefer one default over a menu of options.
- Say why when a rule is easy to skip, for example why the agent starts `feedback --watch` in the same turn as `publish`. Flag new ALWAYS or NEVER rules that give no reason. Keep "always" and "never" for correctness and safety.
- One term per concept: agent, revision, screen, review.
- No duplicated content between `SKILL.md` and `references/`. Link to one source.
- No scripts, secrets, absolute paths or per-agent special cases in this folder.
