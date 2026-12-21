#!/bin/sh
# Read-only inventory of a wip/<topic> folder for BRIEF.md consolidation.
set -eu

usage() {
    cat <<'EOF'
Usage: wip_inventory.sh <wip/topic>

Read-only: counts files inside a wip/<topic> directory, flags if count > 5,
and emits Table of Contents lines in BRIEF.md format.

Options:
  -h, --help    Show this help message and exit
EOF
}

if [ "$#" -eq 0 ]; then
    usage >&2
    exit 2
fi

case "$1" in
    -h|--help)
        usage
        exit 0
        ;;
esac

if [ "$#" -ne 1 ]; then
    echo "Error: expected exactly one <wip/topic> path." >&2
    usage >&2
    exit 2
fi

target="$1"
if [ ! -d "$target" ]; then
    repo_root=$(git rev-parse --show-toplevel 2>/dev/null || true)
    if [ -n "$repo_root" ] && [ -d "$repo_root/$target" ]; then
        target="$repo_root/$target"
    else
        echo "Error: directory not found: $1" >&2
        exit 1
    fi
fi

target=$(CDPATH= cd -- "$target" && pwd)

file_list=$(find "$target" -type f | LC_ALL=C sort)
if [ -z "$file_list" ]; then
    count=0
else
    count=$(printf '%s\n' "$file_list" | wc -l | tr -d ' ')
fi

echo "Directory: $target"
echo "File count: $count"
if [ "$count" -gt 5 ]; then
    echo "Flag: >5 files ($count) — consolidation recommended."
fi
echo ""
echo "## Table of Contents (Scratchpad)"

if [ "$count" -gt 0 ]; then
    printf '%s\n' "$file_list" | while IFS= read -r f; do
        rel=${f#"$target"/}
        case "$rel" in
            context.md)
                echo "- \`context.md\` — Active state and open questions."
                ;;
            discussion.md)
                echo "- \`discussion.md\` — Running log of ideas."
                ;;
            BRIEF.md)
                ;;
            *)
                echo "- \`$rel\` — [One sentence description of what this file is doing/testing]."
                ;;
        esac
    done
fi
