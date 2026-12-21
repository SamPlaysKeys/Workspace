#!/usr/bin/env python3
"""Lint .agents/skills/*/SKILL.md frontmatter, description length, and required triggers.

Stdlib only (no PyYAML dependency). Exits nonzero on any failure.
"""
import argparse
import glob
import os
import re
import subprocess
import sys

MAX_DESC_LEN = 220

# Vendor-managed stub exemption: if upstream steering text is restored in
# agent-browser/SKILL.md, allow it explicitly rather than silently relaxing MAX_DESC_LEN.
DESCRIPTION_LEN_ALLOWLIST = {
    "agent-browser",
}

# Required trigger phrases that must appear in each skill's description
# (includes all four Interactive Workflows triggers from AGENTS.md).
TRIGGERS = {
    "start": ["orient me", "what's next", "where were we", '"start"'],
    "ideate": ["start a storm sesh", "storm session", "brainstorm", "ideate"],
    "consolidate": ["consolidate", "organize this wip", "make a brief"],
    "troubleshoot": ["troubleshoot this", "debug", "go slow", "take our time"],
    "document": ["write this up", "document this", "create a guide"],
    "cross-link": ["cross-link", "index this"],
    "handoff": ["drop a breadcrumb", "dead drop", "close out"],
    "scrub": ["scrub", "sanitize", "prepare for public/artifacts"],
    "smooth-brain-review": ["@smooth-brain-review"],
}


def repo_root() -> str:
    res = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode == 0 and res.stdout.strip():
        return res.stdout.strip()
    return os.getcwd()


def unquote_scalar(val: str) -> tuple[str, bool]:
    """Return (unquoted_value, was_quoted)."""
    v = val.strip()
    if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
        inner = v[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        return inner, True
    if len(v) >= 2 and v[0] == "'" and v[-1] == "'":
        inner = v[1:-1].replace("''", "'")
        return inner, True
    return v, False


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    if not text.startswith("---\n"):
        return {}, ["missing opening YAML frontmatter delimiter '---'"]
    end = text.find("\n---\n", 4)
    if end == -1:
        # Also allow EOF immediately after closing ---
        if text.endswith("\n---"):
            end = len(text) - 4
        else:
            return {}, ["missing closing YAML frontmatter delimiter '---'"]

    block = text[4:end]
    data: dict[str, str] = {}
    lines = block.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if raw[0].isspace():
            errors.append(f"unexpected indented line outside block scalar: {raw!r}")
            i += 1
            continue
        if ":" not in raw:
            errors.append(f"invalid frontmatter line (expected key: value): {raw!r}")
            i += 1
            continue
        key, rest = raw.split(":", 1)
        key = key.strip()
        if not re.match(r"^[A-Za-z0-9_-]+$", key):
            errors.append(f"invalid frontmatter key: {key!r}")
            i += 1
            continue
        rest_stripped = rest.strip()
        if rest_stripped in (">", "|", ">-", "|-"):
            block_lines = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or lines[i].startswith("\t") or not lines[i].strip()):
                block_lines.append(lines[i].strip())
                i += 1
            data[key] = " ".join(l for l in block_lines if l)
            continue

        val, was_quoted = unquote_scalar(rest_stripped)
        if not was_quoted and (": " in val or " #" in val):
            errors.append(f"key '{key}' has unquoted ': ' or ' #' in plain YAML scalar")
        data[key] = val
        i += 1

    return data, errors


def check_skills_dir(skills_dir: str) -> list[str]:
    failures: list[str] = []
    if not os.path.isdir(skills_dir):
        return [f"skills directory not found: {skills_dir}"]

    skill_dirs = sorted(
        d for d in os.listdir(skills_dir)
        if os.path.isdir(os.path.join(skills_dir, d)) and not d.startswith(".")
    )
    if not skill_dirs:
        return [f"no skill subdirectories found in {skills_dir}"]

    for dir_name in skill_dirs:
        skill_md = os.path.join(skills_dir, dir_name, "SKILL.md")
        if not os.path.isfile(skill_md):
            failures.append(f"{dir_name}: missing SKILL.md")
            continue
        with open(skill_md, "r", encoding="utf-8") as fh:
            text = fh.read()

        fm, parse_errs = parse_frontmatter(text)
        for err in parse_errs:
            failures.append(f"{dir_name}: frontmatter error: {err}")

        name = fm.get("name", "")
        if not name:
            failures.append(f"{dir_name}: missing 'name' in frontmatter")
        elif name != dir_name:
            failures.append(f"{dir_name}: frontmatter name {name!r} != directory name {dir_name!r}")

        desc = fm.get("description", "")
        if not desc:
            failures.append(f"{dir_name}: missing or empty 'description' in frontmatter")
            continue

        if dir_name not in DESCRIPTION_LEN_ALLOWLIST and len(desc) > MAX_DESC_LEN:
            failures.append(
                f"{dir_name}: description length {len(desc)} exceeds {MAX_DESC_LEN} chars"
            )

        for phrase in TRIGGERS.get(dir_name, []):
            if phrase.lower() not in desc.lower():
                failures.append(
                    f"{dir_name}: description missing required trigger phrase {phrase!r}"
                )

    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate .agents/skills/*/SKILL.md files.")
    parser.add_argument(
        "--skills-dir",
        help="Path to skills directory (default: <repo_root>/.agents/skills)",
    )
    args = parser.parse_args()

    skills_dir = args.skills_dir or os.path.join(repo_root(), ".agents", "skills")
    failures = check_skills_dir(skills_dir)
    if failures:
        print("Skill lint FAILED:", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1

    count = len(glob.glob(os.path.join(skills_dir, "*", "SKILL.md")))
    print(f"Skill lint OK ({count} skills checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
