#!/usr/bin/env python3
"""Dry-run by default index-linker for docs/ and artifacts/.

Finds the nearest parent README.md above <doc.md>, extracts H1 + first paragraph,
and proposes (or with --apply, inserts idempotently) an index entry.
With --check, reports markdown docs not referenced by any README.md index.
"""
import argparse
import os
import re
import subprocess
import sys


def find_repo_root(start_path: str | None = None) -> str:
    cwd = os.path.abspath(start_path) if start_path else os.getcwd()
    if os.path.isfile(cwd):
        cwd = os.path.dirname(cwd)
    res = subprocess.run(
        ["git", "-C", cwd, "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode == 0 and res.stdout.strip():
        return res.stdout.strip()
    cur = cwd
    while cur and cur != os.path.dirname(cur):
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        cur = os.path.dirname(cur)
    return os.getcwd()


def strip_frontmatter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    meta: dict[str, str] = {}
    if not m:
        return meta, text
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, text[m.end():]


def extract_title_and_summary(doc_path: str) -> tuple[str, str]:
    with open(doc_path, "r", encoding="utf-8") as fh:
        raw = fh.read()
    meta, body = strip_frontmatter(raw)
    lines = body.splitlines()

    title = None
    h1_idx = -1
    for idx, line in enumerate(lines):
        m = re.match(r"^#\s+(.+)$", line.strip())
        if m:
            title = m.group(1).strip()
            h1_idx = idx
            break
    if not title:
        title = meta.get("title") or os.path.splitext(os.path.basename(doc_path))[0].replace("-", " ").title()

    para_lines = []
    in_fence = False
    start = h1_idx + 1 if h1_idx >= 0 else 0
    for line in lines[start:]:
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not s:
            if para_lines:
                break
            continue
        if s.startswith(("#", ">", "|", "---", "- ", "* ")) or re.match(r"^\d+\.\s", s):
            if para_lines:
                break
            continue
        para_lines.append(s)

    if para_lines:
        para = " ".join(para_lines)
        sent = re.split(r"(?<=[.!?])\s+", para, maxsplit=1)[0]
        summary = sent if len(sent) <= 200 else sent[:197].rstrip() + "..."
    else:
        summary = "[One sentence summary]"

    return title, summary


def find_nearest_readme(doc_abs: str, repo_root: str) -> str | None:
    is_readme = os.path.basename(doc_abs).lower() == "readme.md"
    cur = os.path.dirname(os.path.dirname(doc_abs) if is_readme else doc_abs)
    repo_root = os.path.abspath(repo_root)
    while True:
        candidate = os.path.join(cur, "README.md")
        if os.path.isfile(candidate):
            return candidate
        if os.path.abspath(cur) == repo_root or cur == os.path.dirname(cur):
            break
        cur = os.path.dirname(cur)
    return None


def norm_key(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def choose_heading_and_insert(readme_text: str, doc_rel_to_readme: str, system_hint: str) -> tuple[str, str | None, bool]:
    """Return (target_heading, updated_text_or_None_if_already_present, already_linked)."""
    rel_posix = doc_rel_to_readme.replace(os.sep, "/")
    if not rel_posix.startswith("./") and not rel_posix.startswith("../"):
        rel_posix = "./" + rel_posix
    bare_rel = rel_posix[2:] if rel_posix.startswith("./") else rel_posix

    if f"({rel_posix})" in readme_text or f"({bare_rel})" in readme_text:
        return "(already indexed)", None, True

    lines = readme_text.splitlines()
    headings: list[tuple[int, int, str]] = []
    for idx, line in enumerate(lines):
        m = re.match(r"^(#{2,3})\s+(.+)$", line)
        if m:
            headings.append((idx, len(m.group(1)), m.group(2).strip()))

    hint_norm = norm_key(system_hint)
    matched_idx = None
    matched_heading = None
    for idx, _lvl, text in headings:
        t_norm = norm_key(text)
        if t_norm in ("topic index", "frontmatter convention"):
            continue
        if hint_norm and (hint_norm in t_norm or t_norm in hint_norm):
            matched_idx = idx
            matched_heading = text
            break

    if matched_idx is not None:
        # Find end of section before next heading of same or higher/any level
        next_h = len(lines)
        for idx, _lvl, _text in headings:
            if idx > matched_idx:
                next_h = idx
                break
        insert_at = next_h
        while insert_at > matched_idx + 1 and not lines[insert_at - 1].strip():
            insert_at -= 1
        return matched_heading, str(insert_at), False

    # Fallback: insert before ## Frontmatter Convention if present, else append
    for idx, _lvl, text in headings:
        if norm_key(text) == "frontmatter convention":
            heading_name = system_hint.replace("-", " ").title() if system_hint else "General"
            return f"### {heading_name} (new section)", f"NEW_SECTION:{idx}:{heading_name}", False

    heading_name = system_hint.replace("-", " ").title() if system_hint else "Index"
    return f"## {heading_name} (new section)", f"NEW_SECTION:{len(lines)}:{heading_name}", False


def apply_insertion(readme_text: str, locator: str, entry_line: str) -> str:
    lines = readme_text.splitlines()
    if locator.startswith("NEW_SECTION:"):
        _, idx_str, heading_name = locator.split(":", 2)
        idx = int(idx_str)
        prefix = "##" if idx == len(lines) else "###"
        block = [f"{prefix} {heading_name}", entry_line, ""]
        new_lines = lines[:idx] + block + lines[idx:]
    else:
        idx = int(locator)
        new_lines = lines[:idx] + [entry_line] + lines[idx:]
    return "\n".join(new_lines).rstrip() + "\n"


def run_check(roots: list[str], repo_root: str) -> int:
    orphans = []
    for base in roots:
        base_abs = os.path.abspath(base)
        if not os.path.exists(base_abs):
            continue
        readme_contents = []
        for dp, _dirs, fns in os.walk(base_abs):
            for fn in fns:
                if fn.lower() == "readme.md":
                    with open(os.path.join(dp, fn), "r", encoding="utf-8", errors="replace") as fh:
                        readme_contents.append(fh.read())
        all_readmes = "\n".join(readme_contents)

        for dp, _dirs, fns in os.walk(base_abs):
            for fn in sorted(fns):
                if not fn.endswith(".md") or fn.lower() == "readme.md":
                    continue
                full = os.path.join(dp, fn)
                if fn not in all_readmes:
                    orphans.append(os.path.relpath(full, repo_root))

    if orphans:
        print("Unlinked docs (not referenced in any README.md under checked roots):")
        for o in sorted(orphans):
            print(f"  - {o}")
        return 1
    print("All docs are referenced by a README.md index.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Find nearest parent README.md and propose/apply an index link (dry-run by default)."
    )
    parser.add_argument("doc", nargs="?", help="Path to the markdown document to index (or root dir with --check)")
    parser.add_argument("--apply", action="store_true", help="Insert the index entry into README.md")
    parser.add_argument("--check", action="store_true", help="Report docs not referenced by any README.md")
    args = parser.parse_args()

    if args.check:
        repo_root = find_repo_root(args.doc)
        if args.doc:
            roots = [os.path.abspath(args.doc)]
        else:
            roots = [
                os.path.join(repo_root, "docs", "guides"),
                os.path.join(repo_root, "docs", "troubleshooting"),
            ]
        return run_check(roots, repo_root)

    if not args.doc:
        parser.error("doc path is required unless --check is specified")

    doc_abs = os.path.abspath(args.doc)
    if not os.path.isfile(doc_abs):
        print(f"Error: file not found: {args.doc}", file=sys.stderr)
        return 2

    repo_root = find_repo_root(doc_abs)
    readme_abs = find_nearest_readme(doc_abs, repo_root)
    if not readme_abs:
        print(f"Error: no parent README.md found between {doc_abs} and {repo_root}", file=sys.stderr)
        return 1

    title, summary = extract_title_and_summary(doc_abs)
    readme_dir = os.path.dirname(readme_abs)
    rel_to_readme = os.path.relpath(doc_abs, readme_dir).replace(os.sep, "/")
    if not rel_to_readme.startswith("./") and not rel_to_readme.startswith("../"):
        rel_to_readme = "./" + rel_to_readme

    entry_line = f"- [{title}]({rel_to_readme}) - {summary}"

    meta, _ = strip_frontmatter(open(doc_abs, "r", encoding="utf-8").read())
    parts = os.path.relpath(doc_abs, readme_dir).split(os.sep)
    system_hint = parts[0] if len(parts) > 1 else meta.get("system", "")

    readme_text = open(readme_abs, "r", encoding="utf-8").read()
    heading, locator, already = choose_heading_and_insert(readme_text, rel_to_readme, system_hint)
    readme_rel = os.path.relpath(readme_abs, repo_root)

    print(f"Index:   {readme_rel}")
    print(f"Heading: {heading}")
    print(f"Entry:   {entry_line}")

    if already:
        print("Status:  Already linked (no changes).")
        return 0

    if not args.apply:
        print("Mode:    Dry-run (pass --apply to write).")
        return 0

    assert locator is not None
    updated = apply_insertion(readme_text, locator, entry_line)
    with open(readme_abs, "w", encoding="utf-8") as fh:
        fh.write(updated)
    print(f"Status:  Applied to {readme_rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
