# BLUEPRINT.md — format proposal (v0 rough draft)

> **Status**: proposal, not ratified. Derived from `research.md` and the decision log in `discussion.md`. Everything below is open to change.

A blueprint is a **deliverable contract** between a human and an AI agent. It states the outcome, the boundaries, the tests, and the performance the result must reach. It deliberately does **not** state the architecture, stack, file layout, or step order. Any implementation that satisfies the contract is valid.

## Design rules

1. **Architecture-agnostic.** No technology names, frameworks, directory layouts, or implementation steps in the mandatory sections. An "Implementation notes" section may exist, but is optional and non-binding.
2. **Goals are user-facing outcomes**, one sentence each. No "build a REST API in Go" — say what must be true for the user.
3. **Restrictions are invariants with reasons.** A restriction without a reason is a preference and belongs outside the contract.
4. **Requirements are testable.** EARS-style phrasing is recommended: `When <trigger>, the <deliverable> shall <response>`.[60]
5. **Tests are the contract.** Every requirement maps to at least one test. The agent may add tests but may not delete or weaken supplied ones.
6. **Expected outcome/performance is first-class.** It is not just pass/fail: give a metric, a target, and how it is measured.[12]
7. **Blueprint-first on change.** When intent changes, the blueprint changes before the implementation; evidence is recorded against the blueprint version.
8. **Plain Markdown.** No vendor-specific extension, no required tool, no new file type.

## Template

```markdown
---
blueprint: 1
id: short-kebab-case-name
version: 0.1.0
status: draft            # draft | active | superseded
---

# Blueprint: <name>

## Goal
<One sentence. What must be true for the user — no architecture.>

## Restrictions
- R1 — <invariant>. Reason: <why this is non-negotiable>.
- R2 — <invariant>. Reason: <why>.

## Requirements
- REQ-1 — When <trigger>, the <deliverable> shall <observable response>.
- REQ-2 — The <deliverable> shall <always-true property>.

## Tests
- T-1 → REQ-1 — Given <setup>, when <action>, then <observable result>.
- T-2 → REQ-2 — <measurable check and pass condition>.
- T-PERF → REQ-1, REQ-2 — <load/input conditions>; measure <metric>; pass if <target>.
Test command / harness: <how a human or agent runs these>.

## Expected outcome / performance
| Metric | Target | Measurement |
| --- | --- | --- |
| <correctness> | <e.g. 100% of reference cases> | <test suite> |
| <throughput / latency / cost> | <target with tolerance> | <benchmark command> |

## Out of scope
- <explicit exclusion, with pointer to another blueprint if relevant>.

## Delivery evidence (optional)
- Blueprint version used: <version>
- Test results: <link or summary>
- Notes / deviations: <what the agent had to decide>
```

## Worked example

```markdown
---
blueprint: 1
id: sales-csv-summary
version: 0.1.0
status: draft
---

# Blueprint: Sales CSV summary

## Goal
A user can hand over a sales CSV and receive correct per-region totals without manually tallying rows.

## Restrictions
- R1 — The tool must not modify the input file. Reason: source data is evidence.
- R2 — No network access is required at runtime. Reason: it runs on an air-gapped workstation.

## Requirements
- REQ-1 — When a valid sales CSV is supplied, the deliverable shall report the total value per region.
- REQ-2 — The deliverable shall reject malformed rows without aborting the remaining rows.
- REQ-3 — The deliverable shall not report a total for an empty region.

## Tests
- T-1 → REQ-1 — Given the fixture `sales-3-regions.csv`, when the tool runs, then the three region totals match the reference values exactly.
- T-2 → REQ-2 — Given a fixture with one malformed row, when the tool runs, then that row is reported as rejected and all other rows are counted.
- T-3 → REQ-3 — Given a fixture with no region column values, when the tool runs, then no region total is emitted.
- T-PERF → REQ-1 — Given a 100,000-row fixture, measure wall-clock time and peak memory; pass if under 5 s and 512 MB on the reference machine.
Test command / harness: `<command>` in the reference environment.

## Expected outcome / performance
| Metric | Target | Measurement |
| --- | --- | --- |
| Correct totals | 100% of reference cases | T-1, T-2, T-3 |
| Throughput | < 5 s for 100k rows (reference machine) | T-PERF |
| Memory | < 512 MB peak | T-PERF |

## Out of scope
- Forecasting, charting, or writing results back to the CSV.

## Delivery evidence
- Blueprint version used: <filled at delivery>
- Test results: <filled at delivery>
```

Notice what is absent: no language, no framework, no file layout, no CLI flags beyond the test command. A shell script, a compiled binary, and a spreadsheet macro are all valid implementations if they pass the contract.

## What this is not

- Not an `AGENTS.md`: that governs how an agent works in a repo; this governs what the deliverable must achieve.
- Not a plan or task list: those are SDD artifacts and embed a chosen "how".
- Not an eval suite: it borrows eval vocabulary to state targets, but does not replace the harness that measures them.
- Not a vendor config: if it only works inside one tool, it is not a blueprint.
