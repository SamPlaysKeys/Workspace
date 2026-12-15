# Blueprint Standard — Landscape Research

> Status: rough-draft research note, 2026-12-15. Source IDs come from the citation ledger; regenerate the Sources block with `sources.py render --replace-in research.md` rather than editing it by hand.

**Question:** Is there already a standard or method for giving an AI agent goals, restrictions, requirements, tests, and an expected outcome — while leaving the architecture to the agent? Where is the momentum, and what should `BLUEPRINT.md` avoid duplicating?

## Bottom line

Momentum is real and concentrated around **spec-driven development (SDD)**, but it is momentum around *workflows and tools*, not around a neutral file-format standard. The closest thing to a codified spec format is SpecsCore, which is early and essentially unadopted. Standards governance exists at the *agent-instructions* layer (`AGENTS.md`, Agent Skills under the Linux Foundation), but nothing found here governs *what an agent must deliver*. That is the gap a blueprint file would occupy.

## 1. SDD is the established frame — and it matches "what, not how"

GitHub describes Spec Kit as making specs living, executable artifacts and the shared source of truth, with a specify → plan → tasks → implement loop; the whole point is separating the stable "what" from the flexible "how".[1]

Microsoft's June 2026 developer post gives a longer lifecycle — constitution, specify, clarify, plan, tasks, implement, validate — and summarises it as "spec quality = output quality".[42]

Microsoft's September Inside Track article describes SDD being used internally to preserve business intent and reduce the translation loss between stakeholder needs, requirements, design, implementation, and validation.[43]

AWS Kiro emits `requirements.md`, `design.md`, and `tasks.md` per feature, and writes requirements in EARS form ("WHEN … THE SYSTEM SHALL …").[20]

IBM places approaches on a spectrum from spec-anchored to spec-as-source, warning that the latter needs high confidence in the generation pipeline.[2]

For the blueprint idea, this is both validation and warning: the industry has already agreed that intent should precede implementation, so a blueprint is not a novel *principle*. Its novelty has to be in the contract's shape.

## 2. The momentum is in tools, and the empirical evidence is more mixed than the vendor posts

Spec Kit has about 155.7k stars and OpenSpec about 77.2k as of this sweep.[83][85] An independent study of SDD in practice (arXiv:2608.25202, v5 November 2026) found spec files in 73,030 public GitHub repositories, almost all first committed in 2025 or later, attributed to 18 named tools.[5] So the practice is spreading fast.

The same study is the useful counterweight to vendor optimism. It reports that practitioners use SDD selectively, mostly for new features; that implementation detail in specs can help agents while making specs prone to decay; that tool-specific record structures shape what people and agents actually see; and that spec-to-code checks are described mainly when changes are completed rather than continuously.[5] It also notes that SDD is an old idea — specification-before-implementation reaches back through requirements engineering and ISO/IEC/IEEE 29148 — and that the thing that changed is the reader: an agent can consume natural language directly.[5] A blueprint format should treat decay and continuous verification as design problems, not ignore them.

## 3. The closest prior art is SpecsCore — but it is not adopted

SpecsCore is an open, lintable Markdown + YAML format for features, requirements, acceptance criteria, plans, and tasks, with a CLI that queries and lints spec files in CI and pre-commit; it presents itself as portable across AI coding tools.[4][54][56] Its requirements/acceptance-criteria structure is the nearest published match to a "codified deliverable contract".

Adoption, however, is minimal: the repository shows about 9 stars as of this sweep.[84] Its "open standard" claim is aspirational rather than ecosystem-backed. Treat it as a design reference and a naming warning, not as an incumbent.

## 4. The governed standards one layer down

`AGENTS.md` is a deliberately lightweight, open format — "a README for agents", no required fields, used by over 60k open-source projects, with nearest-file precedence for nested instructions.[13] It was donated to the Linux Foundation's Agentic AI Foundation (AAIF) at its formation in December 2025, alongside MCP and goose, with AWS, Anthropic, Block, Bloomberg, Cloudflare, Google, Microsoft, and OpenAI as platinum members.[67] By October 2026 AAIF had ten projects, including Anthropic's Agent Skills, an open format for packaging instructions, scripts, and resources that agents load on demand.[70]

These govern *how an agent behaves* and *how capability is packaged*. None of them describes the deliverable's required outcome. A blueprint would complement that layer rather than compete with it, and plain Markdown keeps it compatible with it.

## 5. Useful vocabularies to borrow, not reinvent

EARS (Easy Approach to Requirements Syntax) is a lightweight requirements syntax from Rolls-Royce work, first published in 2009, using a small keyword set in fixed clause order — ubiquitous, event-driven (`When <trigger>, the <system> shall <response>`), and unwanted-behaviour (`If … then …`) patterns.[60] Kiro's use of it shows a vendor translating that into agent-readable requirements.[20] For outcome and performance, Anthropic's evaluation vocabulary is a better fit than binary acceptance criteria: a task has defined inputs and success criteria, a trial is one attempt, a grader scores aspects of performance, an outcome is the final environment state, and an evaluation harness runs the whole thing.[12] That vocabulary is what lets a blueprint say "expected performance" without naming an architecture.

## 6. Naming collisions

"Agent Blueprint" is already in use by at least one tiny GitHub project that packages skills and docs for coding agents.[77][86] Kore.ai's Agent Blueprint Language (ABL) is a proprietary, schema-driven language for defining *agents* themselves, with `GOAL:`, `CONSTRAINTS:`, `GUARDRAILS:`, and `FLOW:` sections.[80] Neither is a standard for agent-agnostic deliverables, but both make the unqualified phrase ambiguous. Keep the term tied to the `BLUEPRINT.md` filename and to the deliverable contract.

## 7. Coverage gaps in this sweep

No official xAI/Grok specification format surfaced — only community-authored skills. No IEEE/ISO-style standard for an agent deliverable blueprint was found; the closest formal ancestor is the requirements standard ISO/IEC/IEEE 29148 referenced by the empirical study.[5] No sourced evidence was found that any of the major vendors publishes an architecture-agnostic *performance-bearing* deliverable format. These are search-result gaps, not proof of absence.

## Implications for the format

- Position as a **deliverable contract** beside `AGENTS.md` and skills, not another agent-instructions file.
- Do not prescribe a plan or task order; that is what SDD tools already do, and it breaks architecture-agnosticism.
- Make tests and performance targets binding and machine-checkable; the empirical study says verification tends to happen only at completion.[5]
- Keep the core section set small and tool-neutral; borrow EARS and eval vocabulary instead of inventing new syntax.[60][12]
- Treat spec decay explicitly — blueprint-first-on-change, with evidence recorded against the version.

## Sources

[1] https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit
[2] https://www.ibm.com/think/topics/spec-driven-development
[4] https://specscore.md/spec-driven-development
[5] https://arxiv.org/html/2608.25202
[12] https://www.anthropic.com/research/demystifying-evals-for-ai-agents
[13] https://agents.md
[20] https://builder.aws.com/content/3DWagLjqsjIIIJ9evVne8P4ZbD6/kiro-specs-stop-improvising-and-start-planning-features-with-ai
[42] https://developer.microsoft.com/blog/spec-driven-development-ai-native-engineering
[43] https://www.microsoft.com/insidetrack/blog/engineering-the-frontier-firm-sharing-our-ai-native-approach-to-software-development
[54] https://github.com/specscore/specscore
[56] https://specscore.md
[60] https://alistairmavin.com/ears
[67] https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation
[70] https://www.linuxfoundation.org/press/agentic-ai-foundation-announces-four-new-projects-agent-skills-open-responses-openenv-and-opensandbox
[77] https://github.com/botdigit-official/agent-blueprint
[80] https://docs.kore.ai/agent-platform/abl/reference/language-overview
[83] https://api.github.com/repos/github/spec-kit
[84] https://api.github.com/repos/specscore/specscore
[85] https://api.github.com/repos/Fission-AI/OpenSpec
[86] https://api.github.com/repos/botdigit-official/agent-blueprint
