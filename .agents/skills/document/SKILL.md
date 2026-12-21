---
name: document
description: Use when the user says "write this up", "document this", or "create a guide", or when troubleshoot hands off a resolved fix. Writes a docs/troubleshooting or docs/guides page with standard frontmatter.
---

# Document

<objective>
Create consistent, frontmatter-rich documentation. This skill is often called at the end of a `troubleshoot` or `storm session` to graduate findings into permanent reference material.
</objective>

## Triggers
- User asks to "write this up", "document this", or "create a guide".
- Handoff from the `troubleshoot` skill.

## Process

1. Determine the `type` of output requested (`Troubleshooting`, `Guide`, `Reference`, `Design`, `ADR`, or `Index` — must match `VALID_TYPES` in `.github/scripts/guides_frontmatter.py`) vs. Reusable Artifact / Plan Template.
2. Extract the relevant context from the conversation history, **especially the primary external reference URL**.
3. Ensure frontmatter includes all required keys (`type`, `status`, `system`, `category`, `title`, `tags`, `date`, `related_to`, `references`) using the template files below.
4. Save to the appropriate directory:
   - Remediation doc -> `docs/troubleshooting/<system>/<issue-name>.md` (template: [`templates/troubleshooting.md`](templates/troubleshooting.md))
   - Setup/prevention guide -> `docs/guides/<system>/<topic>.md` (template: [`templates/guide.md`](templates/guide.md))
   - Reusable automation templates, scripts, manifests, and AI execution plan templates -> `artifacts/<system>/` or `artifacts/templates/`

## Templates

- **Troubleshooting (Remediation)** (`docs/troubleshooting/<system>/<issue-name>.md`): see [`templates/troubleshooting.md`](templates/troubleshooting.md). Use when documenting a specific error, bug, or failure and how to fix it.
- **Guide (Prevention / Setup)** (`docs/guides/<system>/<topic>.md`): see [`templates/guide.md`](templates/guide.md). Use when documenting how to set something up correctly or avoid an issue entirely.