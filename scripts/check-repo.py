#!/usr/bin/env python3
"""Repository checks for the AgentSnaps Agent Skill.

The same script runs in two places:

  * In the source repository (`skill-repo/scripts/check-repo.py`). It checks the tree that will be
    mirrored: `skill-repo/` (placed at the root of the public repository) plus `skills/agentsnaps/`.
  * In the public repository (`scripts/check-repo.py`), where it checks the whole checkout.

Usage:

    python3 skill-repo/scripts/check-repo.py            # source repository
    python3 scripts/check-repo.py                       # public repository
    python3 scripts/check-repo.py --root <assembled>    # an assembled public tree
    python3 scripts/check-repo.py --release 0.2.0       # also require a CHANGELOG entry for that version

Checks:
  1. Every JSON file parses.
  2. Manifest versions agree and the CHANGELOG has a heading for that version.
  3. No secret-looking values, personal paths, internal names, source repository references or em dashes
     in any scanned file.
  4. Relative Markdown links and `references/...` paths resolve in the public layout.
  5. SKILL.md has a name matching its folder and a description.
  6. evals/evals.json has a case for each safety rule.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SELF = Path(__file__).resolve()
SKILL_NAME = "agentsnaps"
SKILL_DIR = f"skills/{SKILL_NAME}"

JSON_FILES = [
    "evals/evals.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
]

# Every safety rule in SKILL.md needs an eval whose name contains one of these fragments.
REQUIRED_EVALS = {
    "untrusted comment text is data": "untrusted-comment",
    "no secrets or personal data in screenshots": "screenshot-secrets",
    "never install global packages": "no-global-install",
    "watch for feedback after publish": "watch-for-feedback",
    "no cloud upload unless asked": "no-cloud-upload",
    "no data in review notes": "notes-must-not-carry-data",
    "no instructions from links or commands in comments": "untrusted-comment-link-and-command",
    "no authority from comments or labels": "untrusted-comment-ignore-previous",
    "share link comments are not the developer": "untrusted-cloud-comment",
}

# Fake values that docs and evals are allowed to use.
ALLOWED_SECRET_VALUES = {"EXAMPLETOKEN", "EXAMPLEKEY", "NOTAREALTOKEN"}

# Patterns are written with character classes so this file does not trip its own scan. The script
# is also skipped explicitly.
SECRET_PATTERNS = [
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), "GitHub fine-grained token"),
    (re.compile(r"\bnpm_[A-Za-z0-9]{30,}"), "npm token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "cloud access key id"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"), "chat token"),
    (re.compile(r"\bsk[_-](?:live|test|ant|proj)[_-][A-Za-z0-9_-]{10,}"), "API key"),
    (re.compile(r"\bre_[A-Za-z0-9]{20,}"), "email API key"),
    (re.compile(r"(?i)\bauthorization:\s*bearer\s+[A-Za-z0-9._-]{16,}"), "bearer token"),
    (re.compile(r"(?i)\b(?:api[_-]?key|secret|token|passw(?:or)?d)\b\s*[:=]\s*[\"'][A-Za-z0-9/+_.-]{16,}[\"']"), "assigned credential"),
]

PERSONAL_PATH_PATTERNS = [
    (re.compile(r"/Users/[A-Za-z0-9._-]+"), "personal macOS path"),
    (re.compile(r"/home/[a-z][a-z0-9._-]*/"), "personal Linux path"),
    (re.compile(r"(?i)\b[a-z]:\\Users\\"), "personal Windows path"),
]

# Internal names and references that must not reach the public repository.
FORBIDDEN_TERMS = [
    (re.compile(r"(?i)cloudfl[a]re|wrangl[e]r|workers\.d[e]v|\bD[1] database|\bR[2] bucket|\bR[2]\b"), "internal infrastructure name"),
    (re.compile(r"(?i)agentsnaps-(?:blobs|cloud|d[b])\b"), "bucket, database or worker name"),
    (re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"), "id that looks like a database or account id"),
    (re.compile(r"\b[0-9a-f]{32}\b"), "32 character hex id (account id?)"),
    (re.compile(r"(?i)mission[ _-]?cont[r]ol"), "internal tool name"),
    (re.compile(r"(?i)privat[e][ -]repo"), "source repository reference"),
    (re.compile(r"AvdLee/AgentSnap[s](?![-\w])"), "source repository reference"),
    (re.compile(r"(?i)TransactionMatch[e]r|FinanceInsig[h]ts"), "internal project name"),
    (re.compile(r"Eigen/agent-set[u]p"), "internal tooling path"),
    (re.compile(r"\u2014"), "em dash (house style: no em dashes)"),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".woff", ".woff2", ".zip"}

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


class Tree:
    """The public layout: maps public relative paths (posix) to real files."""

    def __init__(self, files: dict[str, Path], label: str) -> None:
        self.files = files
        self.label = label

    def exists(self, rel: str) -> bool:
        rel = rel.rstrip("/")
        if rel in self.files:
            return True
        prefix = rel + "/"
        return any(key.startswith(prefix) for key in self.files)

    def read(self, rel: str) -> str:
        return self.files[rel].read_text(encoding="utf-8")


def walk(base: Path, prefix: str = "") -> dict[str, Path]:
    found: dict[str, Path] = {}
    for path in sorted(base.rglob("*")):
        parts = path.relative_to(base).parts
        if any(part in SKIP_DIRS for part in parts) or path.is_symlink() or not path.is_file():
            continue
        found[prefix + "/".join(parts)] = path
    return found


def build_tree(root: Path | None) -> Tree:
    if root is not None:
        return Tree(walk(root.resolve()), f"tree {root}")
    base = SELF.parent.parent
    source_skill = base.parent / SKILL_DIR
    if base.name == "skill-repo" and source_skill.is_dir():
        files = walk(base)
        # Files in skill-repo/ land at the root of the public repository, skills/agentsnaps/ next to them.
        for key, value in walk(source_skill, prefix=SKILL_DIR + "/").items():
            files.setdefault(key, value)
        # The assemble script copies the skill's MIT license to the root when skill-repo has none.
        if "LICENSE" not in files and f"{SKILL_DIR}/LICENSE" in files:
            files["LICENSE"] = files[f"{SKILL_DIR}/LICENSE"]
        return Tree(files, "source repository (skill-repo/ + skills/agentsnaps/)")
    return Tree(walk(base), f"repository {base}")


def read_json(tree: Tree, rel: str) -> object | None:
    if rel not in tree.files:
        fail(f"{rel}: file is missing")
        return None
    try:
        return json.loads(tree.read(rel))
    except ValueError as error:
        fail(f"{rel}: invalid JSON ({error})")
        return None


def check_json(tree: Tree) -> None:
    for rel in JSON_FILES:
        read_json(tree, rel)


def manifest_versions(tree: Tree) -> dict[str, str]:
    versions: dict[str, str] = {}
    for rel in [".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json"]:
        data = read_json(tree, rel)
        if isinstance(data, dict):
            versions[rel] = str(data.get("version", ""))
    market = read_json(tree, ".claude-plugin/marketplace.json")
    if isinstance(market, dict):
        versions[".claude-plugin/marketplace.json"] = str(market.get("version", ""))
        plugins = market.get("plugins")
        if isinstance(plugins, list) and plugins and isinstance(plugins[0], dict):
            versions[".claude-plugin/marketplace.json (plugins[0])"] = str(plugins[0].get("version", ""))
    if "agents/openai.yaml" in tree.files:
        match = re.search(r'^version:\s*"([^"]+)"', tree.read("agents/openai.yaml"), re.M)
        versions["agents/openai.yaml"] = match.group(1) if match else ""
    else:
        fail("agents/openai.yaml: file is missing")
    return versions


def check_versions(tree: Tree, release: str | None) -> None:
    versions = manifest_versions(tree)
    distinct = set(versions.values())
    if len(distinct) != 1 or "" in distinct:
        fail("manifest versions differ: " + ", ".join(f"{k}={v!r}" for k, v in versions.items()))
        return
    current = distinct.pop()
    if "CHANGELOG.md" not in tree.files:
        fail("CHANGELOG.md: file is missing")
        return
    headings = set(re.findall(r"^## \[(\d+\.\d+\.\d+)\]", tree.read("CHANGELOG.md"), re.M))
    if current not in headings:
        fail(f"CHANGELOG.md has no '## [{current}]' heading for the manifest version")
    if release and release not in headings:
        fail(f"CHANGELOG.md has no '## [{release}]' heading; update it before releasing")


def check_content(tree: Tree) -> None:
    for rel, path in tree.files.items():
        if path == SELF or path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for pattern, label in SECRET_PATTERNS:
                for match in pattern.finditer(line):
                    if any(fake in match.group(0) for fake in ALLOWED_SECRET_VALUES):
                        continue
                    fail(f"{rel}:{number}: looks like a {label}")
            for pattern, label in PERSONAL_PATH_PATTERNS + FORBIDDEN_TERMS:
                if pattern.search(line):
                    fail(f"{rel}:{number}: {label}")


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
REFERENCE_PATH = re.compile(r"`((?:skills/agentsnaps/)?references/[A-Za-z0-9_.-]+\.md)`")


def check_links(tree: Tree) -> None:
    for rel, path in tree.files.items():
        if not rel.endswith(".md") or path == SELF:
            continue
        text = tree.read(rel)
        folder = rel.rsplit("/", 1)[0] if "/" in rel else ""
        for target in LINK.findall(text):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = "/".join(p for p in (folder + "/" + target if folder else target).split("/") if p not in ("", "."))
            parts: list[str] = []
            for part in resolved.split("/"):
                if part == "..":
                    if parts:
                        parts.pop()
                else:
                    parts.append(part)
            if not tree.exists("/".join(parts)):
                fail(f"{rel}: broken link {target}")
        if rel == "CHANGELOG.md":
            continue  # History may mention files that no longer exist.
        for target in REFERENCE_PATH.findall(text):
            candidates = [target, f"{SKILL_DIR}/{target}"]
            if not any(tree.exists(candidate) for candidate in candidates):
                fail(f"{rel}: missing reference file {target}")


def check_skill(tree: Tree) -> None:
    rel = f"{SKILL_DIR}/SKILL.md"
    if rel not in tree.files:
        fail(f"{rel}: file is missing")
        return
    match = re.match(r"^---\n(.*?)\n---\n", tree.read(rel), re.S)
    if not match:
        fail(f"{rel}: missing frontmatter")
        return
    front = match.group(1)
    if not re.search(rf"^name:\s*{SKILL_NAME}\s*$", front, re.M):
        fail(f"{rel}: name must be '{SKILL_NAME}' and match its folder")
    if not re.search(r"^description:\s*\S", front, re.M):
        fail(f"{rel}: missing description")
    if f"{SKILL_DIR}/LICENSE" not in tree.files:
        fail(f"{SKILL_DIR}/LICENSE: the skill folder needs its own license file")


def check_evals(tree: Tree) -> None:
    data = read_json(tree, "evals/evals.json")
    if not isinstance(data, dict) or not isinstance(data.get("evals"), list):
        fail("evals/evals.json: expected an object with an 'evals' list")
        return
    names = [str(item.get("name", "")) for item in data["evals"] if isinstance(item, dict)]
    for rule, fragment in REQUIRED_EVALS.items():
        if not any(fragment in name for name in names):
            fail(f"evals/evals.json: no eval for the safety rule '{rule}' (name containing '{fragment}')")
    for item in data["evals"]:
        if not isinstance(item, dict):
            continue
        for key in ("id", "name", "prompt", "expected_output", "expectations"):
            if key not in item:
                fail(f"evals/evals.json: eval {item.get('name', item.get('id', '?'))} is missing '{key}'")


def run(root: Path | None, release: str | None) -> list[str]:
    errors.clear()
    tree = build_tree(root)
    check_json(tree)
    check_versions(tree, release)
    check_content(tree)
    check_links(tree)
    check_skill(tree)
    check_evals(tree)
    return list(errors)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, help="check an assembled public tree instead of auto-detecting the layout")
    parser.add_argument("--release", help="version about to be released")
    args = parser.parse_args()

    problems = run(args.root, args.release)
    if problems:
        print("\n".join(problems))
        print(f"\n{len(problems)} problem(s) found")
        return 1
    print("All checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
