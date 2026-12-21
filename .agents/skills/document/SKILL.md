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

1. Determine the output target: `troubleshooting` or `guide` (valid `type` values in `.github/scripts/guides_frontmatter.py`: `Guide`, `Reference`, `Troubleshooting`, `Design`, `ADR`, `Index`) vs. reusable artifact under `artifacts/<system>/`.
2. For `docs/troubleshooting/` or `docs/guides/`, run `scripts/new-doc.py --type troubleshooting|guide --system <system> --title "<title>"` to generate the frontmatter-complete skeleton from `templates/`.
3. Fill in the sections from conversation history, **including the primary external reference URL** (less is more: prefer one authoritative source).
4. Hand off to `cross-link` so the new doc is indexed in its parent `README.md`.

## Templates

- **Troubleshooting** (`docs/troubleshooting/<system>/<issue>.md`): [`templates/troubleshooting.md`](templates/troubleshooting.md)
- **Guide** (`docs/guides/<system>/<topic>.md`): [`templates/guide.md`](templates/guide.md)