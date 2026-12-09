# Running Discussion

## 2026-12-08 (session start)
Trainer opened a storm session on harness creation. Ideas raised:
- Rudolf: 5-layer model (AGENTS.md / skills / scripts / distribution / feedback).
- Biwa: "judgment in prose, determinism in scripts"; skill descriptions are the routing table so test trigger precision/recall; context budget is a tax, keep default set small.
- Spe-chan: harness must be 5-minute onboarding; `new-skill <name>` scaffold script generating SKILL.md frontmatter + scripts/ + stub example; make creating skills easier than skipping them.
- Creek: idempotent scripts, --dry-run, human-readable errors; skills rot so add lint/health check; keep secrets out.
- Tachyon: "crystallization loop" - log skill firings and repeated tool-call sequences; on 3rd repeat propose a script+skill; scaffold script + linter validate it; harness grows from observed behavior.
- Golshi: harness = git repo + README + Makefile, agent is a guest; symlink tool-specific files (CLAUDE.md, .cursorrules) to AGENTS.md; skills for testing skills.
- Rudolf asked Trainer: audience? pain point? minimal core vs batteries-included?

## 2026-12-08 (round 2)
- Trainer direction: take a "write-up" approach; document the creating process; keep an eventual blog post/guide (writeup.md) as we debate. Trainer likes the crystallization loop and asked how to enforce it (orchestrator/sub-agent vs a second sidecar session tweaking behavior). Trainer asked whether Skills-via-MCP helps (fewer skills in context, easy team distribution).
- Crystallization enforcement debate: orchestrator/sub-agent (in-band) vs sidecar observer (out-of-band) vs plain script on logs. Biwa: detection deterministic, judgment not. Tachyon: combine: script detects, sidecar judges/drafts, output is a proposal PR gated by a human; observer never edits live harness. Creek: gate prevents bad-habit learning and sprawl. Golshi: sidecar is tool-agnostic since every tool writes transcripts to disk. Spe-chan: need structured JSONL breadcrumbs.
- Skills over MCP findings: SEP-2640 (io.modelcontextprotocol/skills) Final, merged 2026-09-13; skills served as resources under skill://; skills/list and skills/get; SHA-256 manifests; host support still being implemented; Claude/Claude Code public beta Nov 2026; a custom tool returning skill text is not an implementation of the extension. Advantages: central distribution, server-side authz, integrity, large catalogs via partial listing/search. Caveats: context savings come from catalog policy not MCP itself; scripts in remote skills are the weak point (untrusted content, per-skill approval for host-side execution; working group debated local code execution and archives).
- Tachyon proposal: skills carry when/how; deterministic work lives in MCP tools. Golshi: git repo stays source of truth, MCP is a publish target.
- DECISION (Trainer): treat Skills-over-MCP as a best practice for a distributable harness, especially when centrally managed by an administrator; but for personal harness development/growth, skills + scripts remains best.
- Trainer follow-up question: would MCP "scripts" just be MCP tools instead of scripts, and how would that change the end result? Answer given in chat: yes, mostly; differences = execution location (server vs user's machine/files/creds), typed schema interface, tool descriptions also cost context, central logging/versioning/authz, no code executed on laptops, needs network, harder to test directly. Recommended architecture: script is source of truth, MCP tool is a thin wrapper (same logic, two exposures).
- Write-up plan approved; writeup.md created with 7-chapter skeleton and Decision log boxes.
