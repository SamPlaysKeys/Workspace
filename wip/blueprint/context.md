# Context: Blueprint Standard

**Goal**: Design `BLUEPRINT.md` as a codified, vendor-neutral standard for handing an AI agent a set of goals, restrictions, requirements, tests, and an expected outcome/performance target — and having it produce something that meets the goals without prescribing the architecture used to get there. This is the natural extension of "tell it what you want, not what to do": the *what* is fixed and verifiable, the *how* is the agent's to choose.

**Current State**: Rough draft started 2026-12-15. Folder is `wip/blueprint/` per Master. A source sweep has been completed (`research.md`) and a v0 format proposal drafted (`BLUEPRINT.md`). Positioning established in `discussion.md`: this is a **deliverable contract**, not an agent-instructions file and not a plan/task list. Nearest prior art is spec-driven development (Spec Kit, Kiro, OpenSpec) and SpecsCore's open Markdown+YAML spec format; neither fully covers the architecture-agnostic, performance-bearing case.

**Open Questions** *(canonical list in `discussion.md`; mirrored here)*:
- Does "blueprint" collide too hard with existing `agent-blueprint` repos and Kore.ai's Agent Blueprint Language? **OPEN**.
- Which sections are mandatory in v0, and which are optional extensions? **OPEN** (proposal: five mandatory).
- How should expected *performance* be expressed so it is measurable but not gameable? **OPEN**.
- Are tests authored by the human, the agent, or both — and can the agent ever modify them? **OPEN** (proposal: human tests binding, agent may add).
- Is a linter/validator part of the standard or an optional add-in? **OPEN**.
- Where does this land when it leaves `wip/` — `docs/` as reference, or `artifacts/` as a reusable template? **OPEN**.
- Is this software-only, or does it generalize to non-code deliverables? **OPEN**.
- How does a blueprint stay living (update-before-implementation) without the decay problem found in SDD practice? **OPEN**.
- Relationship to SDD tools: complement, profile, or competing format? **OPEN** (proposal: complement).

**Key Constraints**: Architecture-agnostic by design — no stack, framework, file layout, or implementation steps in the core format. Tool- and vendor-neutral: plain Markdown, no proprietary extension. Must coexist with `AGENTS.md` (how the agent works in this repo), not replace it. Outcome/performance is a first-class field, not an afterthought. Keep the core small; push complexity into optional sections. Follow this repo's `AGENTS.md` engagement rules (checkpoint before broad edits, append rather than replace).

**Next step**: Review the v0 format and decision log with Master, then either expand into a worked multi-example spec or promote the template to `artifacts/` with a lint rule.
