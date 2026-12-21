---
name: handoff
description: Use when the user says "drop a breadcrumb", "dead drop", "close out", or asks to pause or wrap up. Records state, next step, decisions, and git state in BACKLOG.md under Active Sessions.
---

# Handoff (Dead Drop / Breadcrumb)

<objective>
Create an explicit, structured capture of session state. Leave enough context so a future session (same human, different agent, or both) can pick up exactly where this one left off without re-litigating settled decisions.
</objective>

## Triggers
- User says "drop a breadcrumb" or "leave a breadcrumb".
- User says "make a dead drop" or "dead drop".
- User says "close out", "write a handoff", or "let's pause here".
- Agent detects the session is ending and context is long (proactively ask: "Want me to drop a breadcrumb before we wrap?").

## Process

1. **Assess State**: Briefly review what was just completed, what is currently in-flight, and any open threads or blockers.
2. **Generate Template**: Run `scripts/dead_drop.sh` (read-only) to print a prefilled Full Dead Drop template with today's date and current git state, then fill in the summary fields. For a "quick crumb", use the fallback format below.
3. **Save**: Insert the completed entry directly under `## Active Sessions` in `BACKLOG.md` (newest first; do not append at EOF). If in a Storm Session, also update `wip/<topic>/context.md`.

## Quick Bread Crumb (Fallback)
**Use when**: User explicitly asks for a "quick crumb" or is in a rush. Insert under `## Active Sessions` in `BACKLOG.md`:

```markdown
> YYYY-MM-DD HH:MM — [Brief note on what's happening and what's next]
```