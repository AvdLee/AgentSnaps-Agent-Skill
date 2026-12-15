# Security Policy

## Scope

This repository holds instructions for coding agents (a skill), plugin manifests, evals, repository checks and CI. It contains no service code.

In scope:

- Skill text that could lead an agent to leak a secret, upload data without being asked, install software on its own, or follow instructions found in untrusted content such as a reviewer's comment.
- A secret, key or token committed to the repository or its history.
- Problems in the GitHub workflows (for example script injection or excessive permissions).

For the AgentSnaps CLI and the hosted service (agentsnaps.ai), use the same reporting channels below. Say which one your report is about.

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Use GitHub's private vulnerability reporting: open the **Security** tab of this repository and choose **Report a vulnerability**. If that is not available, email support@agentsnaps.ai with "AgentSnaps security" in the subject.

Include what you found, where (file and line, command or URL), and what an attacker or a mistaken agent could do with it. Do not include real tokens, share links or personal data.

You can expect an acknowledgement within a few working days. Fixed issues are listed in [CHANGELOG.md](CHANGELOG.md).

## If you committed a secret

Revoke the token or key first, then remove it from the repository. Removing it from a later commit does not make it safe, because history stays public.

## Supported versions

Only the latest release receives fixes.
