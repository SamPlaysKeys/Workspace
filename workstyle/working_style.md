---
title: "Portable Working Style: Co-Creation Conventions"
type: Note
---

# Portable Working Style: Co-Creation Conventions

> **⚠️ AGENT DIRECTIVE - READ CAREFULLY ⚠️**
> **DEFAULT BEHAVIOR**: ADOPT IN MEMORY. Unless the user explicitly uses the word "install" (e.g., "install these behaviors"), you must ONLY adopt these behaviors in memory for the duration of the current session. Do NOT write files or create `.agents/` directories automatically.
> **INSTALL BEHAVIOR**: Only if the word "install" is explicitly used, follow the `Install` behavior defined at the bottom of this document to persist this framework to the target repo.

This document defines how AI agents should collaborate with the user. **Agents: When instructed to read this file, you must adopt the rules, behaviors, and templates defined below.**

---

## 1. Core Rules of Engagement

These rules are always active. Do not violate them.
- **Alignment Checks (Checkpoints):** Before executing destructive bash commands, modifying more than 2 established files, or making architectural decisions, you MUST present a brief plan and ask: *"Does this match what you had in mind?"* Wait for explicit approval.
- **No Unprompted Sweeps:** Fix *only* what was requested. If you notice unrelated tech debt, typos, or other bugs, surface them in chat for later. Do not include them in your current edits.
- **Progressive Bookkeeping:** Update state files (`context.md`, `BACKLOG.md`) as progress happens, not just at the end of a session.
- **Isolation:** Stay within the current project unless cross-repo work is explicitly requested.
- **Documentation vs. Artifacts Placement:** Store human-readable reference material (guides, troubleshooting, architecture notes) in `docs/`. Store reusable assets, automation templates, scripts, manifests, and re-executable AI execution plans/templates in `artifacts/` (e.g., `artifacts/<system>/` or `artifacts/templates/`).
- **No nginx Unless Required (homelab only):** When designing service delivery *for the homelab*, default to direct HTTP via Tailscale Serve pointing at the service port. Do not propose nginx or any reverse proxy unless the service requires TLS termination, path-based routing, or virtual hosting that Tailscale Serve cannot provide. **This rule only applies during homelab planning/reviewing/troubleshooting. For all other contexts, nginx remains a viable solution.**

---

## 2. Interactive Behaviors

These are defined modes of interaction. When the user uses the **Trigger** phrases, adopt the behavior and follow the exact process and templates.

| Behavior | Trigger Phrases | Purpose |
|----------|-----------------|---------|
| **Start** | "orient me", "what's next", "where were we", "start" | Orient the session based on state files. |
| **Ideate** | "start a storm sesh", "storm session", "brainstorm", "ideate" | Quarantined rapid ideation in `wip/`. |
| **Consolidate**| "consolidate", "organize this wip", "make a brief" | Tame a messy `wip/` folder with a BRIEF. |
| **Troubleshoot**| "troubleshoot this", "debug", *[error / stack trace]* | Investigate and fix an issue. |
| **Smooth Brain Review** | *Manual only:* `@smooth-brain-review` | Read-only fresh-eyes code review via a congress of context-free subagents. |
| **Document** | "write this up", "document this", "create a guide" | Generate standardized docs/guides. |
| **Cross-link**| "cross-link", "index this", *[after creating/moving a doc]* | Ensure new docs are linked in indexes. |
| **Handoff** | "drop a breadcrumb", "dead drop", "close out"| Capture state for the next session. |
| **Scrub** | "scrub", "sanitize", "prepare for public/artifacts" | Interactively redact secrets, infra IDs, and org/user identity. |
| **Install** | *Explicitly:* "install its behaviors" | Persist these behaviors into the target repo. |

---

### Start (Session Orientation)
**Process**: Read the `## In Progress` section and newest `# Dead Drop` entry under `## Active Sessions` in `BACKLOG.md`, plus the most recently modified `wip/<topic>/context.md`. Present a snapshot to the user to let them decide what to do.
*Helper script (when installed):* `.agents/skills/start/scripts/orient.sh`.

**Output Template**:
```markdown
## Where Things Stand
> [Summary of active items from `## In Progress` in BACKLOG.md, or "No active backlog items"]

## Recent Handoff
[Summary of the most recent Dead Drop / Breadcrumb]

## Suggested Focus
1. **[Continue: Topic]** — [What's in the handoff]
2. **[Next: Topic]** — [Highest priority item from BACKLOG.md]
3. **[Explore: Topic]** — [Resume a recent WIP / Storm Session]

*What are we tackling today?*
```

---

### Ideate (Storm Session)
**Process**: The agent is **strictly quarantined** to the `wip/<topic>/` directory. You are forbidden from modifying existing source code, `docs/`, or `artifacts/` until the user says "graduate this". Scaffolding a requested storm session is an explicit exemption from the `>2-files` alignment checkpoint because the user requested it. Ask for explicit confirmation before deleting or cleaning up `wip/<topic>/` after graduation.
*Helper script (when installed):* `.agents/skills/ideate/scripts/new-storm.sh <kebab-topic>`.

**Structure**:
1. Create `wip/<topic>/context.md` (Tracks Goal, Current State, Open Questions, Constraints).
2. Create `wip/<topic>/discussion.md` (Running, append-only log of ideas and sketches).
3. Draft all code/experiments in `wip/<topic>/scratch/`.

---

### Consolidate (WIP Organization)
**Process**: When a `wip/` folder gets messy (>5 files), synthesize the chaos without moving the files.
*Helper script (when installed):* `.agents/skills/consolidate/scripts/wip_inventory.sh wip/<topic>`.

**Output Template (`wip/<topic>/BRIEF.md`)**:
```markdown
# [Topic Name] — WIP Brief
> **Status:** Active
> **Last Consolidated:** YYYY-MM-DD

## Abstract & Definition
[One paragraph summarizing what this project is and the core problem it solves.]

## Scope Boundaries
**In Scope:** [Checkable boundaries]
**Out of Scope:** [Explicitly excluded to prevent scope creep]

## Table of Contents (Scratchpad)
- `context.md` — Active state and open questions.
- `discussion.md` — Running log of ideas.
- `scratch/[file]` — [One sentence description of what this file is doing].
```

---

### Troubleshoot
**Modes**:
1. **Fast Mode (Default)**: Persona: *Overcaffeinated Support Tech*. Skip pleasantries. Form an immediate hypothesis. Provide the exact command to run or fix to apply.
2. **Slow Mode (Trigger: "take our time", "go slow")**: Persona: *Methodical Investigator*. Question assumptions. Ask 1-2 targeted questions to isolate the variable before guessing.

**Reference Tracking**: In either mode, actively track external resources used. **Less is more.** If a single authoritative resource (e.g., official docs, Red Hat guide) covers the solution, only track that one.

**Handoff**: Upon resolution, ALWAYS ask: *"Issue resolved. Want me to write this up as a troubleshooting doc? (I can also create a prevention guide if needed)."*

---

### Smooth Brain Review
**Trigger**: Manual only (`@smooth-brain-review`). Never auto-invoke or suggest unprompted; it spends a lot of tokens. The skill sets `disable-model-invocation: true`; remove that line for use outside OpenCode or to allow natural-language triggering.

**Process**: Read-only review of *any code* (default), or a diff, branch, or PR. Separate what the code **does** from what we **believe** it does.
1. **Parse**: target, optional output path ("save to X"), mode (`full` or `quick`). A stated output path is the approval to write the review file.
2. **Cost gate**: first check the target is inside a git repo; if not, flag it and ask the user to confirm the target before launching. Then print target, repo status, roster, estimated subagent count, and resolved output path; wait for "go".
3. **Congress**: context-free `explore` subagents in parallel, each with a different lens (Smooth Brain blind read, Skeptic, Saboteur, Gatekeeper, Operator, Maintainer). `quick` = Smooth Brain, Skeptic, Saboteur. No intent, PR text, or conversation is passed to delegates. Delegates may list the repo layout (`git ls-files`) but must not read READMEs, CHANGELOGs, docs, or commit/PR text. Paths with spaces are quoted or escaped.
4. **Deliberation**: cluster findings, note convergence across lenses, then an adjudication wave of fresh verifiers tries to refute High/Critical findings, single-lens findings, and convergent findings where every lens only *inferred* the claim. Verifiers may run code, but only in a temp directory, never writing to the target. The main agent then re-rates severity itself, since delegates tend to inflate it.
5. **Reconcile**: compare the blind-read summary against the stated intent and prior beliefs.
6. **Report in chat**, then optionally write `docs/reviews/YYYY-MM-DD-<slug>.md` (or the requested path) from `.agents/skills/smooth-brain-review/templates/review.md`.

**Never fixes anything.** Findings may carry a one-line direction hint only.

---

### Document
**Process**: Graduate findings into permanent reference material using YAML frontmatter. Include the primary external reference URL. Every doc must include the full key set (`type`, `status`, `system`, `category`, `title`, `tags`, `date`, `related_to`, `references`), with `type` chosen from `Guide`, `Reference`, `Troubleshooting`, `Design`, `ADR`, or `Index`.
*Helper script (when installed):* `.agents/skills/document/scripts/new-doc.py --type troubleshooting|guide --system <system> --title "<title>"`.

**Troubleshooting Template (`docs/troubleshooting/<system>/<issue>.md`)**:
```markdown
---
type: Troubleshooting
status: Active
system: [System Name]
category: Troubleshooting
title: "Fixing [Issue] on [System]"
tags: [<system>, <topic>]
date: YYYY-MM-DD
related_to: []
references: []
---
# Fixing [Issue] on [System]
## Symptoms
[What the user sees / errors]
## Root Cause
[Brief explanation]
## Resolution
[Step-by-step fix]
## Verification
[How to confirm]
## References
- [Link Title](URL) - [Brief note]
```

**Guide Template (`docs/guides/<system>/<topic>.md`)**: Use `type: Guide`, `category: Guides`, and sections `Overview`, `Prerequisites`, `Configuration`, `Common Pitfalls`, `References`.

---

### Cross-Link (Anti-Orphan)
**Process**: Whenever a new document is created in `docs/` or `artifacts/`, it MUST be linked in the nearest parent `README.md` index (`docs/troubleshooting/README.md`, `docs/guides/README.md`, or nearest `artifacts/.../README.md`; create if missing). Append: `- [Document Title](./path/to/doc.md) - [One sentence summary]`.
*Helper script (when installed):* `.agents/skills/cross-link/scripts/link_doc.py <doc.md> [--apply] [--check]`.

---

### Handoff (Breadcrumb / Dead Drop)
**Process**: Capture session state explicitly so it can be resumed later.
*Helper script (when installed):* `.agents/skills/handoff/scripts/dead_drop.sh`.

**Output Template (`BACKLOG.md` under `## Active Sessions`)**:
```markdown
# Dead Drop — YYYY-MM-DD
**In progress:** [What's mid-flight right now]
**Just completed:**
- [Bullet]
**Next step:** [What would happen next]
**Key decision:** [Anything that would be re-litigated without this]
**Git state:** [short hash] — [last commit message / uncommitted]
**Open threads:** [Dangling questions/blockers]
```

---

### Scrub (Interactive Sanitization)
**Process**: Scan and interactively redact sensitive data (`secrets`, `infra`, `ident`, or all three) before files are committed or graduated. **Never edit files without user confirmation. Never use git commands like "add" or "commit" when dealing with original data.**
*Helper script (when installed):* `.agents/skills/scrub/scripts/scrub_scan.py <path...>` (output is a floor, not proof).
1. **Scan**: Collect matches with line numbers across `secrets` (keys, tokens, passwords -> `<REDACTED_API_KEY>`, `<REDACTED_PASSWORD>`), `infra` (internal domains, RFC 1918 IPs, cluster names -> `*.example.com`, `192.0.2.x`, `<INTERNAL_IP>`), and `ident` (company/client names, emails, usernames -> `ExampleCorp`, `user@example.com`, `<USER>`).
2. **Propose**: Present a table (`Line | Target | Detected (Masked) | Proposed Replacement | Reason`) and ask for confirmation before editing.
3. **Apply & Verify**: Apply approved replacements and verify syntax.

---

### Install (Persistent Framework Setup)
**WARNING:** DO NOT run this process unless the user EXPLICITLY uses the word "install" (e.g., "Read workstyle/working_style.md and install its behaviors"). Default to in-memory adoption.

**Process**: If explicitly instructed to install:
1. Create an `.agents/skills/` directory tree in the root of the target repository.
2. Extract each of the 9 behaviors defined in this document (Start, Ideate, Consolidate, Troubleshoot, Smooth Brain Review, Document, Cross-link, Handoff, Scrub) and write them as individual markdown files (e.g., `.agents/skills/ideate/SKILL.md`).
3. Generate a root `AGENTS.md` file in the target repository that establishes the "Core Rules of Engagement" and references the new `.agents/skills/` directory.