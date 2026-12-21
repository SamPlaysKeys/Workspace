#!/usr/bin/env python3
"""Read-only scanner for secrets, infrastructure identifiers, and user/org identity.

Never modifies any files. Masks matches to first 2 / last 2 characters only
so raw secrets are never echoed to stdout.
"""
import argparse
import json
import os
import re
import shutil
import sys

VALID_TARGETS = ("secrets", "infra", "ident")

SECRET_PATTERNS = [
    ("private key header", re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----"), "<REDACTED_PRIVATE_KEY>"),
    ("AWS access key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "<REDACTED_AWS_KEY>"),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"), "<REDACTED_GITHUB_TOKEN>"),
    ("API sk- token", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "<REDACTED_API_KEY>"),
    ("JWT token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"), "<REDACTED_JWT>"),
]

INFRA_PATTERNS = [
    ("RFC 1918 IPv4", re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b"), "<INTERNAL_IP>"),
    ("CGNAT IPv4", re.compile(r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b"), "<TAILSCALE_CGNAT_IP>"),
    ("internal hostname", re.compile(r"\b[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:local|internal)\b", re.IGNORECASE), "<INTERNAL_HOST>.example.com"),
]

IDENT_PATTERNS = [
    ("email address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "user@example.com"),
    ("macOS user path", re.compile(r"/Users/[A-Za-z0-9._-]+"), "/Users/<USER>"),
]

SKIP_EMAIL_DOMAINS = ("@example.com", "@example.org", "@example.net", "@users.noreply.github.com")


def mask_value(value: str) -> str:
    if len(value) <= 4:
        return "*" * len(value)
    return f"{value[:2]}...{value[-2:]}"


def load_ident_terms(path: str) -> list[tuple[str, re.Pattern[str], str]]:
    terms = []
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            term = raw.strip()
            if not term or term.startswith("#"):
                continue
            pat = re.compile(re.escape(term), re.IGNORECASE)
            terms.append((f"ident term ({mask_value(term)})", pat, "ExampleCorp"))
    return terms


def iter_files(paths: list[str]) -> list[str]:
    collected = []
    for p in paths:
        if not os.path.exists(p):
            raise FileNotFoundError(f"Path not found: {p}")
        if os.path.isfile(p):
            collected.append(p)
        else:
            for root, dirs, files in os.walk(p):
                dirs[:] = sorted(d for d in dirs if d != ".git")
                for fn in sorted(files):
                    collected.append(os.path.join(root, fn))
    return collected


def scan_file(filepath: str, targets: set[str], ident_terms: list[tuple[str, re.Pattern[str], str]]) -> list[dict]:
    try:
        with open(filepath, "rb") as bf:
            raw = bf.read()
    except OSError as exc:
        print(f"Warning: could not read {filepath}: {exc}", file=sys.stderr)
        return []
    if b"\x00" in raw:
        return []
    text = raw.decode("utf-8", errors="replace")

    findings = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if "secrets" in targets:
            for label, pat, repl in SECRET_PATTERNS:
                for m in pat.finditer(line):
                    findings.append({
                        "file": filepath,
                        "line": lineno,
                        "target": "secrets",
                        "rule": label,
                        "masked": mask_value(m.group(0)),
                        "proposed": repl,
                    })
        if "infra" in targets:
            for label, pat, repl in INFRA_PATTERNS:
                for m in pat.finditer(line):
                    findings.append({
                        "file": filepath,
                        "line": lineno,
                        "target": "infra",
                        "rule": label,
                        "masked": mask_value(m.group(0)),
                        "proposed": repl,
                    })
        if "ident" in targets:
            for label, pat, repl in IDENT_PATTERNS:
                for m in pat.finditer(line):
                    val = m.group(0)
                    if label == "email address" and any(val.lower().endswith(d) for d in SKIP_EMAIL_DOMAINS):
                        continue
                    findings.append({
                        "file": filepath,
                        "line": lineno,
                        "target": "ident",
                        "rule": label,
                        "masked": mask_value(val),
                        "proposed": repl,
                    })
            for label, pat, repl in ident_terms:
                for m in pat.finditer(line):
                    findings.append({
                        "file": filepath,
                        "line": lineno,
                        "target": "ident",
                        "rule": label,
                        "masked": mask_value(m.group(0)),
                        "proposed": repl,
                    })
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only scanner for secrets, infra identifiers, and identity strings."
    )
    parser.add_argument("paths", nargs="+", metavar="PATH", help="File(s) or directories to scan")
    parser.add_argument(
        "--targets",
        default="secrets,infra,ident",
        help="Comma-separated targets from: secrets,infra,ident (default: all)",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--ident-terms", metavar="FILE", help="File with extra org/codename terms (one per line)")
    args = parser.parse_args()

    requested = {t.strip().lower() for t in args.targets.split(",") if t.strip()}
    unknown = requested - set(VALID_TARGETS)
    if not requested or unknown:
        print(f"Error: invalid targets {sorted(unknown)}; valid choices: {', '.join(VALID_TARGETS)}", file=sys.stderr)
        return 2

    ident_terms = []
    if args.ident_terms:
        if not os.path.isfile(args.ident_terms):
            print(f"Error: --ident-terms file not found: {args.ident_terms}", file=sys.stderr)
            return 2
        ident_terms = load_ident_terms(args.ident_terms)

    try:
        files = iter_files(args.paths)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    betterleaks_path = shutil.which("betterleaks")
    all_findings = []
    for f in files:
        all_findings.extend(scan_file(f, requested, ident_terms))

    if args.json:
        payload = {
            "betterleaks_available": bool(betterleaks_path),
            "note": (
                "betterleaks is on PATH (preferred secrets engine); fallback regex scan also executed."
                if betterleaks_path
                else "betterleaks not found on PATH; executed built-in fallback regexes."
            ),
            "findings": all_findings,
        }
        print(json.dumps(payload, indent=2))
        return 0

    if betterleaks_path:
        print(
            f"# Note: `betterleaks` is on PATH ({betterleaks_path}) and is the preferred secrets engine; "
            "running fallback regex scan as well."
        )
    if not all_findings:
        print("No fallback-regex matches found. (Remember: script output is a floor, not proof.)")
        return 0

    print("file:line | target | detected (masked) | proposed replacement")
    for item in all_findings:
        print(
            f"{item['file']}:{item['line']} | {item['target']} | "
            f"{item['masked']} ({item['rule']}) | {item['proposed']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
