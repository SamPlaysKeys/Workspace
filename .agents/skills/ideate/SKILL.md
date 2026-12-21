---
name: ideate
description: Use when the user says "start a storm sesh", "storm session", "brainstorm", or "ideate". Quarantines work to wip/<topic>/ (no source or docs edits) until told to graduate.
---

# Ideate (Storm Session)

<objective>
Provide a safe, quarantined space for exploring net-new ideas without risking accidental changes to established code or documentation. All work must remain in the `wip/` directory until explicitly graduated.
</objective>

## Triggers
- User says "start a storm session" or "storm sesh"
- User says "let's brainstorm" or "ideate"
- User wants to explore a complex new feature before committing to an architecture.

## The Quarantine Rule
**CRITICAL**: While the `ideate` skill is active, you are strictly forbidden from modifying existing source code, production files, or files in `docs/` or `artifacts/`. 
All scratchpad work, drafts, and code experiments MUST be written to `wip/<topic>/`.

## Process

1. **Identify Topic**: If the user hasn't provided a topic name, ask for a short kebab-case name (e.g., `api-gateway-design`).
2. **Scaffold Directory**: Run `scripts/new-storm.sh <kebab-topic>` to create `wip/<topic>/context.md`, `discussion.md`, and `scratch/` from `templates/`. Scaffolding a requested storm session is an explicit exemption from the `>2-files` alignment checkpoint because the user requested it.
3. **Acknowledge Quarantine**: Inform the user that the Storm Session is active and all work is safely quarantined to `wip/<topic>/`.
4. **Iterate**: Capture ongoing state in `context.md` (Goal, Current State, Open Questions, Constraints) and append dated entries to `discussion.md`.
5. **Graduate**: When ready, ask where to move the artifacts (source code, `artifacts/`, or `document` skill). Ask for explicit confirmation before deleting or cleaning up `wip/<topic>/`.