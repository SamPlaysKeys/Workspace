#!/bin/sh
# Read-only orientation snapshot from BACKLOG.md and wip/*/context.md.
set -eu

usage() {
    cat <<'EOF'
Usage: orient.sh

Read-only: prints the ## In Progress section and newest # Dead Drop entry
under ## Active Sessions from BACKLOG.md, plus the most recently modified
wip/*/context.md path. Works from any subdirectory of the repository.

Options:
  -h, --help    Show this help message and exit
EOF
}

case "${1:-}" in
    -h|--help)
        usage
        exit 0
        ;;
    "")
        ;;
    *)
        echo "Error: unexpected argument '$1'." >&2
        usage >&2
        exit 2
        ;;
esac

repo_root=$(git rev-parse --show-toplevel 2>/dev/null || true)
if [ -z "$repo_root" ]; then
    echo "Error: must be run inside a git repository." >&2
    exit 1
fi

backlog="$repo_root/BACKLOG.md"
if [ ! -f "$backlog" ]; then
    echo "Error: BACKLOG.md not found at $backlog" >&2
    exit 1
fi

echo "=== BACKLOG: ## In Progress ==="
awk '
    /^## In Progress$/ { in_sec=1; print; next }
    in_sec && (/^---$/ || /^## /) { exit }
    in_sec { print }
' "$backlog"

echo ""
echo "=== BACKLOG: Newest Dead Drop (under ## Active Sessions) ==="
awk '
    /^## Active Sessions$/ { in_as=1; next }
    in_as && /^## / { exit }
    in_as && /^# Dead Drop/ {
        if (found) exit
        found=1
        print
        next
    }
    found && (/^---$/ || /^## /) { exit }
    found { print }
' "$backlog"

echo ""
echo "=== Most Recently Modified wip/*/context.md ==="
latest_ctx=""
if [ -d "$repo_root/wip" ]; then
    # Portable mtime sort using python3 if available, else ls -t fallback
    if command -v python3 >/dev/null 2>&1; then
        latest_ctx=$(python3 -c '
import glob, os, sys
root = sys.argv[1]
paths = glob.glob(os.path.join(root, "wip", "*", "context.md"))
if paths:
    newest = max(paths, key=lambda p: os.path.getmtime(p))
    print(os.path.relpath(newest, root))
' "$repo_root")
    else
        # POSIX fallback when python3 is unavailable
        latest_ctx=$(ls -1t "$repo_root"/wip/*/context.md 2>/dev/null | head -n 1 || true)
        if [ -n "$latest_ctx" ]; then
            latest_ctx=${latest_ctx#"$repo_root"/}
        fi
    fi
fi

if [ -n "$latest_ctx" ]; then
    echo "$latest_ctx"
else
    echo "(none)"
fi
