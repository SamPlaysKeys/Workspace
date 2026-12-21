---
name: start
description: Use when a session begins or the user says "orient me", "what's next", "where were we", or a bare "start". Summarizes BACKLOG.md and the latest handoff into 3 focus options; invents no tasks.
---

# Start — Session Orientation

<objective>
Provide a structured snapshot of the workspace to help the user decide what to work on. This prevents the agent from guessing the next task and puts the user in control.
</objective>

## Triggers
- User says "start", "what's next", "where were we", or "orient me".
- First interaction in a new working session.

## Process

1. **Read Backlog State**: Read the `## In Progress` section of `BACKLOG.md` to see active items.
2. **Read Handoff**: Read the newest `# Dead Drop` entry under `## Active Sessions` in `BACKLOG.md`, and check the most recently modified `wip/<topic>/context.md`.
3. **Format Output**: Use the strict template below to present a compact snapshot. Do NOT invent tasks. 

## Template

```markdown
## Where Things Stand
> [Summary of active items from `## In Progress` in BACKLOG.md, or "No active backlog items"]

## Recent Handoff
[One paragraph summary of the most recent Dead Drop / Breadcrumb]

## Suggested Focus
1. **[Continue: Topic]** — [What's in the handoff]
2. **[Next: Topic]** — [Highest priority item from BACKLOG.md]
3. **[Explore: Topic]** — [Resume a recent WIP / Storm Session]

*What are we tackling today?*
```