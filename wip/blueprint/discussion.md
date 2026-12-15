# Discussion: Blueprint Standard

> Rough-draft decision log, 2026-12-15. "Proposed" items are MeadowBot's suggestions, not decisions made by Master. Append new entries rather than editing older ones.

## 2026-12-15 — D1: Folder and filename
Master named the work item "blueprint" and specified `wip/*`. Use `wip/blueprint/` and the filename `BLUEPRINT.md`. **Master's choice.** Other `agent-blueprint` projects and Kore.ai's ABL use similar words; keep the name tied to this exact filename and purpose.

## 2026-12-15 — D2: Positioning
*Proposed.* A blueprint is a deliverable contract: goals, restrictions, requirements, tests, expected outcome. SDD tools (Spec Kit, Kiro, OpenSpec) already own the specify→plan→tasks→implement workflow, and `AGENTS.md` owns agent behaviour. A blueprint should complement both, not reimplement them. **OPEN** for Master's confirmation.

## 2026-12-15 — D3: Architecture-agnosticism is the defining constraint
*Proposed.* The core format must not name a stack, framework, layout, or step order. This is the sharpest difference from SDD plans and Kiro's `design.md`. Optional "Implementation notes" may exist but are explicitly non-binding. Trade-off: less guidance for weaker models — the same concern the harness-creation notes track under "mixed-model distribution". **OPEN** on how to handle weak-model cases.

## 2026-12-15 — D4: Five mandatory sections
*Proposed.* Goal, Restrictions, Requirements, Tests, Expected outcome/performance are mandatory. Out of scope and Delivery evidence are optional extensions. Rationale: every mandatory section corresponds to a distinct failure mode (wrong target, violated boundary, unmet behaviour, unverifiable done, unmeasured quality). **OPEN**.

## 2026-12-15 — D5: Tests are binding; agent may add but not weaken
*Proposed.* Human-supplied tests cannot be deleted or loosened; agent-supplied tests can be added. Rationale: the empirical SDD study found spec↔code checks mostly happen at completion, so the tests need to be fixed before work begins. Question left open: what happens when a supplied test is genuinely wrong? **OPEN**.

## 2026-12-15 — D6: Performance is a first-class field
*Proposed.* "Expected outcome/performance" is mandatory and uses metric + target + measurement method, borrowing Anthropic's task/trial/grader/outcome vocabulary. This is the piece SDD's binary acceptance criteria do not cover, and the piece that makes architecture interchangeable. **OPEN** on how to stop metric gaming (e.g. a model tuning to the benchmark).

## 2026-12-15 — D7: Plain Markdown, no new extension
*Proposed.* Use `BLUEPRINT.md` with optional YAML frontmatter for id/version/status. No `.blueprint` file type, no new syntax to learn. Keeps it compatible with `AGENTS.md` and tool-neutral. **OPEN** on whether a future linter needs stricter frontmatter.

## Open questions carried into next round
- Does a blueprint describe a single deliverable or a system of them? How are blueprints composed?
- Can one blueprint be executed by multiple agents in parallel, and who owns the evidence section?
- What is the minimum viable validator: a linter for missing sections, or an actual test runner?
- Should the format require an explicit "assumptions" section to make unstated context visible?
- How does a blueprint survive model improvement — is there a pruning/expiry path, as in harness-creation?
- Non-software deliverables: does the same five-section core hold for documents, analyses, designs?
- Where does the template live when it leaves `wip/`: `docs/` as reference or `artifacts/` as reusable template?
