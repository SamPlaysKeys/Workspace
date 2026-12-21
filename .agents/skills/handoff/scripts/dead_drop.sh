#!/bin/sh
# Print-only prefilled Dead Drop template. Never writes to BACKLOG.md.
set -eu

usage() {
    cat <<'EOF'
Usage: dead_drop.sh

Print a prefilled Full Dead Drop template to stdout using today's date
and the current git state (short HEAD, last commit subject, clean/dirty).
Read-only: never modifies BACKLOG.md.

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

today=$(date '+%Y-%m-%d')

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    short_head=$(git rev-parse --short HEAD 2>/dev/null || printf 'no-commits')
    last_subject=$(git log -1 --pretty=%s 2>/dev/null || printf 'no commits yet')
    if [ -n "$(git status --porcelain 2>/dev/null)" ]; then
        dirty_state="uncommitted changes"
    else
        dirty_state="clean"
    fi
    git_line="$short_head — $last_subject ($dirty_state)"
else
    git_line="not a git repository"
fi

cat <<EOF
# Dead Drop — $today

**In progress:** [One sentence — what's mid-flight right now]

**Just completed:**
- [Brief bullet]
- [Brief bullet]

**Next step:** [One sentence — what would happen next if the session continued]

**Key decision:** [One sentence — anything that would be re-litigated without this — or "none"]

**Git state:** $git_line

**Open threads:** [Any dangling questions or blocked items — or "none"]
EOF
