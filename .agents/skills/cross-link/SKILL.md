---
name: cross-link
description: Use after creating or moving a doc, or when the user says "cross-link" or "index this". Adds the doc to its README index so no file is orphaned.
---

# Cross-Link — Anti-Orphan Convention

<objective>
Ensure no file is orphaned. Whenever a new document is graduated or created, it must be linked in the appropriate README or index file.
</objective>

## Triggers
- A new file is created in `docs/` or `artifacts/`.
- User says "cross-link this" or "index this".
- Automatically runs at the end of the `document` skill.

## Process

1. **Preview Link**: Run `scripts/link_doc.py <doc.md>` (dry-run by default) to locate the nearest parent `README.md`, extract the H1/summary, and preview the target heading and `- [Title](./path/to/doc.md) - Summary` line.
2. **Apply**: Pass `--apply` (or create the parent `README.md` if missing) to insert the entry idempotently. Use `--check` to audit `docs/guides/` and `docs/troubleshooting/` for orphaned docs.
3. **Update Related**: If the new doc heavily references another existing doc, add a "Related" link at the bottom of the older doc.