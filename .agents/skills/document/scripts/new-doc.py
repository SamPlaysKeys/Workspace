#!/usr/bin/env python3
"""Create a new troubleshooting or guide document from document/templates/.

Derives frontmatter defaults matching .github/scripts/guides_frontmatter.py
without importing it (no git-at-import side effects). Refuses to overwrite.
"""
import argparse
import datetime
import os
import re
import subprocess
import sys

STOP = {"and", "the", "for", "with", "without", "md", "guide", "readme", "in", "of", "to", "on"}
SYSTEMS = {
    "ansible": "Ansible Automation Platform (AAP)",
    "bigfix": "HCL BigFix",
    "dev-environment": "Dev Environment",
    "github-actions": "GitHub Actions",
    "gpu": "NVIDIA GPU",
    "jamboard": "Google Jamboard (baracus)",
    "openbao": "OpenBao",
    "openshift": "OpenShift Container Platform",
    "openshift-virtualization": "OpenShift Virtualization",
}


def q(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "untitled"


def repo_root() -> str:
    res = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0 or not res.stdout.strip():
        raise RuntimeError("Must be run inside a git repository.")
    return res.stdout.strip()


def build_tags(system_slug: str, title_slug: str) -> list[str]:
    toks = [system_slug]
    toks += [
        t
        for t in re.split(r"[-_]", title_slug)
        if len(t) > 2 and t not in STOP and not t.isdigit()
    ]
    return list(dict.fromkeys(toks))


def render_doc(doc_type: str, system: str, title: str) -> tuple[str, str]:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    tpl_dir = os.path.normpath(os.path.join(script_dir, "..", "templates"))
    tpl_name = "troubleshooting.md" if doc_type == "troubleshooting" else "guide.md"
    with open(os.path.join(tpl_dir, tpl_name), "r", encoding="utf-8") as fh:
        tpl = fh.read()

    system_slug = slugify(system)
    title_slug = slugify(title)
    system_display = SYSTEMS.get(system_slug, system.strip())
    today = datetime.date.today().isoformat()
    tags = build_tags(system_slug, title_slug)
    category = "Troubleshooting" if doc_type == "troubleshooting" else "Guides"
    type_val = "Troubleshooting" if doc_type == "troubleshooting" else "Guide"

    # Replace frontmatter values and placeholder H1 in template
    lines = tpl.splitlines()
    out_lines = []
    in_fm = False
    fm_done = False
    h1_replaced = False
    for idx, line in enumerate(lines):
        if idx == 0 and line.strip() == "---":
            in_fm = True
            out_lines.append(line)
            continue
        if in_fm and not fm_done:
            if line.strip() == "---":
                fm_done = True
                out_lines.append(line)
                continue
            if line.startswith("type:"):
                out_lines.append(f"type: {type_val}")
            elif line.startswith("system:"):
                out_lines.append(f"system: {system_display}")
            elif line.startswith("category:"):
                out_lines.append(f"category: {category}")
            elif line.startswith("title:"):
                out_lines.append(f"title: {q(title.strip())}")
            elif line.startswith("tags:"):
                out_lines.append("tags: [" + ", ".join(tags) + "]")
            elif line.startswith("date:"):
                out_lines.append(f"date: {today}")
            else:
                out_lines.append(line)
            continue
        if not h1_replaced and line.startswith("# "):
            out_lines.append(f"# {title.strip()}")
            h1_replaced = True
            continue
        out_lines.append(line)

    subdir = "troubleshooting" if doc_type == "troubleshooting" else "guides"
    rel_path = os.path.join("docs", subdir, system_slug, f"{title_slug}.md")
    return rel_path, "\n".join(out_lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a troubleshooting or guide doc with standard frontmatter."
    )
    parser.add_argument("--type", required=True, choices=["troubleshooting", "guide"], help="Document type")
    parser.add_argument("--system", required=True, help="System name or slug (e.g. openshift, tailscale)")
    parser.add_argument("--title", required=True, help="Document title")
    parser.add_argument("--dry-run", action="store_true", help="Print target path and content without writing")
    args = parser.parse_args()

    try:
        root = repo_root()
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    rel_path, content = render_doc(args.type, args.system, args.title)
    abs_path = os.path.join(root, rel_path)

    if os.path.exists(abs_path):
        print(f"Error: '{rel_path}' already exists; refusing to overwrite.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[dry-run] Would write: {rel_path}")
        print(content, end="")
        return 0

    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    with open(abs_path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(f"Created {rel_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
