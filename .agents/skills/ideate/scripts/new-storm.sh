#!/bin/sh
# Quarantine rule: scaffolds only under wip/<topic>/; touches nothing outside wip/.
set -eu

usage() {
    cat <<'EOF'
Usage: new-storm.sh <kebab-topic>

Scaffold a quarantined Storm Session under wip/<kebab-topic>/ containing
context.md, discussion.md (with the first dated entry), and scratch/.
Refuses to overwrite an existing directory and touches nothing outside wip/.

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
    echo "Error: expected exactly one <kebab-topic> argument." >&2
    usage >&2
    exit 2
fi

topic="$1"
case "$topic" in
    *[!a-z0-9-]*|-*|*-|*--*|"")
        echo "Error: topic '$topic' must be lowercase kebab-case (e.g. api-gateway-design)." >&2
        exit 2
        ;;
esac

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
tpl_dir=$(CDPATH= cd -- "$script_dir/../templates" && pwd)

repo_root=$(git rev-parse --show-toplevel 2>/dev/null || true)
if [ -z "$repo_root" ]; then
    echo "Error: must be run inside a git repository." >&2
    exit 1
fi

target_dir="$repo_root/wip/$topic"
if [ -e "$target_dir" ]; then
    echo "Error: '$target_dir' already exists; refusing to overwrite." >&2
    exit 1
fi

timestamp=$(date '+%Y-%m-%d %H:%M')
topic_title=$(printf '%s' "$topic" | tr '-' ' ')

mkdir -p "$target_dir/scratch"

sed -e "s|{{TOPIC_TITLE}}|$topic_title|g" \
    -e "s|{{TOPIC}}|$topic|g" \
    "$tpl_dir/context.md" > "$target_dir/context.md"

sed -e "s|{{TIMESTAMP}}|$timestamp|g" \
    -e "s|{{TOPIC}}|$topic|g" \
    "$tpl_dir/discussion.md" > "$target_dir/discussion.md"

echo "Scaffolded quarantined Storm Session at: wip/$topic/"
echo "  - wip/$topic/context.md"
echo "  - wip/$topic/discussion.md"
echo "  - wip/$topic/scratch/"
