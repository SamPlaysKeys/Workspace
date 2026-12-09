# Building a Harness: A Process Guide (DRAFT)

> Status: working draft from a storm session. Written as a guide to the *process* of creating a harness (personal or distributed), not just the end result. Tool-agnostic on purpose: no opencode-vs-claude-vs-pi arguments.

**Intended reader**: Someone who wants to build an agent harness, either for themselves or to distribute to a team. (TBD: confirm audience.)

**Core principles (so far)**
- Judgment goes in prose; determinism goes in scripts.
- One source of truth (AGENTS.md + skills in a git repo); thin per-tool shims (e.g. symlink CLAUDE.md -> AGENTS.md).
- Context budget is finite: skill descriptions are always loaded, bodies load on demand. Small default set.
- Personal harness growth = skills + scripts. Distributed/centrally-managed harness = best served via Skills-over-MCP, wrapping the same scripts.

## Chapter outline (ordered by the steps of building, not by feature)

### 1. Start with AGENTS.md
The constitution: always-loaded rules and conventions. Keep it short. Symlink tool-specific files to it.
**Decision log**
- Options: per-tool instruction files vs single AGENTS.md + shims. Chose: single source + shims (tool-agnostic).

### 2. Add your first skill
A skill is a directory with SKILL.md (YAML frontmatter name + description) plus optional references/scripts. The description is the routing table: treat it as the thing to test (trigger precision/recall).
**Decision log**
- Why keep the default set small: every description costs context in every session.

### 3. Move repeatable steps into scripts
If a step must run identically every time (scaffolding, linting, report formatting), it belongs in a script the skill calls, not in prose the model may forget. Scripts should be idempotent, support --dry-run, and emit human-readable errors.
**Decision log**
- Judgment in prose vs determinism in scripts (Biwa's principle).

### 4. Script the skill creation
A `new-skill <name>` scaffold that generates SKILL.md frontmatter, a scripts/ folder and a stub example, plus a linter that validates it. Making a skill should be easier than skipping it.

### 5. Close the loop with crystallization
The harness grows from observed behavior.
- Detect (deterministic): a script counts repeated tool-call sequences / skill firings from structured logs; flags a candidate at N>=3.
- Judge & draft (agent): a sidecar observer session (out-of-band, reads transcripts) decides if it is worth a skill and drafts skill+script.
- Gate (human): output is a proposal/PR; the observer never edits the live harness.
**Decision log**
- Options considered: orchestrator/sub-agent (in-band; worker grades itself, competes for context), sidecar observer (out-of-band; depends on readable logs, may drift), plain script on logs (cheap/repeatable but cannot judge value). Chose: script detects + sidecar judges + human gates.
- Requires a shared breadcrumb log (e.g. JSONL of skill fired / command run).
- Risk: harness teaching itself bad habits and skill sprawl -> proposal queue with human approval.

### 5b. (placeholder) Enforcement details - open question

### 6. Choose a distribution path: git vs MCP
- Personal harness: skills + scripts in a repo. Simple, offline, testable. Still best for personal development and growth.
- Distributed / centrally administered harness: Skills-over-MCP is a best practice. Benefits: central distribution with no per-machine drift, server-side authz (different teams see different skills), integrity via SHA-256 manifests, large catalogs via partial listing + search-then-fetch.
- Caveats: host support still being implemented; context savings come from catalog policy (what you list), not from MCP itself; scripts inside remote skills are the weak spot (spec treats skill content as untrusted; host-side execution needs per-skill approval).
- Recommended pattern: scripts remain the source of truth (tested locally, runnable in CI); an MCP tool is a thin wrapper over the script for the distributed case; the skill says when/how to use the tool.
- Keep the git repo as source of truth; MCP is a publish target. Clients lacking the extension see ordinary resources.
Sources: https://modelcontextprotocol.io/extensions/skills/overview ; https://modelcontextprotocol.io/seps/2640-skills-extension (SEP-2640, Final, merged 2026-09-13); https://claude.com/resources/articles/skills-over-mcp-tasks-and-more (public beta, Nov 2026); https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/delivering-agent-skills-over-mcp/4562722

### 7. Keep it healthy
Lint skills in CI, detect rot (renamed commands, dead references), telemetry on which skills fire, keep secrets out of the harness.

## Open items for the write-up
- Confirm audience and pain point.
- Minimal core + opt-in packs vs batteries-included default harness.
- Worked example / sample repo layout.
