# Building a Harness: A Process Guide (DRAFT)

> Status: working draft from a storm session. Written as a guide to the *process* of creating a harness (personal or distributed), not just the end result. Tool-agnostic on purpose: no opencode-vs-claude-vs-pi arguments.

**Intended reader**: Someone who wants to build an agent harness, either for themselves or to distribute to a team. (TBD: confirm audience.)

**Core principles (so far)**
- Judgment goes in prose; determinism goes in scripts.
- One source of truth (AGENTS.md + skills in a git repo); thin per-tool shims (e.g. symlink CLAUDE.md -> AGENTS.md).
- Context budget is finite: skill descriptions are always loaded, bodies load on demand. Small default set.
- Personal harness growth = skills + scripts. Distributed/centrally-managed harness = best served via Skills-over-MCP, wrapping the same scripts.
- Say what you want and why, not how. Give the goal, the reasons, and completion criteria; prescribe steps only when order or completeness matters.
- Structure expires: rules that patched an old model's gap become anti-patterns as models improve. Harnesses need a pruning loop as well as a growth loop.
- Script mechanics, not problem-solving paths: script steps whose value comes from execution (lint, format, fetch, test runner, scaffolding); don't script the route the model takes to solve a problem. Keep narrow tools that enforce a boundary or that testing shows are useful. *(Biwa's rule; decision test: "does this step's value come from execution or from judgment?")*

## Chapter outline (ordered by the steps of building, not by feature)

### 1. Start with AGENTS.md
The baseline always-loaded context: it states what the repo is for and its non-obvious gotchas, favoring goals and reasons over prescriptive rules. Keep it short and lightweight: say what the repo is for, then spend tokens on gotchas that can't be seen by reading the repo. Avoid the obvious, and use progressive disclosure (point to skills or files instead of inlining). For rules you do keep, say when they apply and why. Beware conflicting instructions across layers (for example, a system prompt saying "leave documentation as appropriate" vs a skill saying "DO NOT add comments"). Symlink tool-specific files to it.
**Decision log**
- Options: per-tool instruction files vs single AGENTS.md + shims. Chose: single source + shims (tool-agnostic).
- Rules vs judgment: prefer goal+reason over prescriptive rules; remove outdated rules.

### 2. Add your first skill
A skill is a directory with SKILL.md (YAML frontmatter name + description) plus optional references/scripts. The description is the routing table: treat it as the thing to test (trigger precision/recall).

> **Box: Description budget**
> - Descriptions are always-loaded context and also the routing signal. Target is **short AND discriminating**, not merely short.
> - **Draft rules**: one sentence on *what*, one on *when*; no examples, no boosters (`IMPORTANT`/`MUST`/`CRITICAL`), nothing duplicating the body. Details belong in the `SKILL.md` body or a `references/` tree loaded on demand.
> - **Measure two things**: (1) total description bytes across the harness via a deterministic lint script; (2) trigger precision/recall on a small should-fire / should-not-fire prompt set, before and after shortening.
> - **Hypothesis, not rule**: a Skills-over-MCP working group member proposed ~200 chars per description for runtime discovery—treat this as a hypothesis to test, not a rule. Specific budget number = **OPEN**.
> - **Evidence caveat**: the cited evidence tests system prompts and *tool* descriptions (e.g., cutting the `TodoWrite` description from ~9,100 chars to a one-liner + status enum). Applying this to *skill* descriptions is our inference, not something the sources measured.

**Decision log**
- Why keep the default set small: every description costs context in every session.
- Short descriptions: inference from tool-description evidence; verify with trigger tests.

### 3. Move repeatable steps into scripts
If a step must run identically every time (scaffolding, linting, report formatting), it belongs in a script the skill calls, not in prose the model may forget. Scripts should be idempotent, support --dry-run, and emit human-readable errors. Follow the **script mechanics** rule: script steps whose value comes from execution, not the route the model takes to solve a problem; keep narrow tools that enforce a boundary or that testing shows are useful. Prefer expressive interfaces/parameters (e.g., enums) over long examples in tool/script docs.
**Decision log**
- Judgment in prose vs determinism in scripts (Biwa's principle).
- Scripts vs narrow tools (tension): "anything scriptable should be scripted" vs Anthropic's *Unhobbling* warning that narrow tools become a ceiling because the author decides in advance what the model can do. Resolution (Biwa): script mechanics where value comes from execution; don't script problem-solving paths; keep narrow tools that enforce a boundary or that testing shows are useful.

### 4. Script the skill creation
A `new-skill <name>` scaffold that generates SKILL.md frontmatter, a scripts/ folder and a stub example, plus a linter that validates it. Making a skill should be easier than skipping it.

### 5. Close the loop: post-session improvement
Harnesses grow from real work—at root, the crystallization principle (*"anything done three times is worth automating"*). Rather than building automated background machinery for v1, the primary loop is a user-driven **retro**.

#### The retro: user-driven post-session improvement
- **Triggers (DECIDED)**:
  1. The user asks for a retro.
  2. The agent **offers** a retro after a bunch of hard tasks or user corrections.
  - Offered, never forced; no automatic background writing by default (consistent with Chapter 6 evidence that mandated structure costs more than offered structure).
- **Input (DECIDED — Tachyon's recommendation, Trainer deferred)**: tiered.
  - **Primary**: progressive bookkeeping files (`discussion.md` / `context.md`) when enabled—already curated, cheap, and harness-owned.
  - **Fallback**: the session transcript when bookkeeping is off or did not capture an in-the-moment correction verbatim.
  - *Caveats*: bookkeeping may lose the verbatim nuance of in-the-moment corrections; transcripts are large, noisy, and tool-specific in format; a retro run inside the live session can also draw on the session's own context *(our inference, not from a source)*.
- **Authority (DECIDED by Trainer)**: **hard invariant — the retro never edits live skills, scripts, or `AGENTS.md` directly.** It must **stage a proposal** in one of two tiers:
  - **Tier 1 — "Plan and approve"**: write the planned change as a plan in chat or a file and ask the user for approval (best for small changes).
  - **Tier 2 — "Worktree and PR"**: create a new git worktree, make the change there, open a PR, and share it with the user (best for larger corrections and locked-down environments).
  - **Selection rule** *(Biwa's proposal, to be confirmed)*: small change -> Tier 1; large change OR an environment policy that locks the harness -> Tier 2 (policy can force Tier 2). Exact size threshold = **OPEN**.
- **Design rules borrowed from Hermes** *(our adoption candidates)*:
  - **Patch-first order** (anti-sprawl and description-budget protection): (1) patch a skill loaded this session -> (2) patch an existing umbrella skill -> (3) add a support file -> (4) only then create a new skill.
  - **Small targeted diffs** rather than full rewrites (easier to review and cannot quietly drop an existing warning).
  - **"Do not save" list**: environment-specific failures (e.g., missing binaries or credentials), negative claims (`"X doesn't work"`), transient errors resolved in-session, one-off task narratives, and unresolved failures written up as methods.
  - **Signal priority**: user corrections are the strongest signal; also update loaded skills that turned out wrong or incomplete.
  - **Budget check**: any proposal that adds description bytes must replace or prune something (see Chapter 2).
- **Landing zone**: improvements land in the **personal** layer first; promoting to a shared/team library is a separate reviewed step (cf. Tailscale Aperture's *Reviewed* mode in Chapter 7).

> **Sidebar — Case study: Hermes Agent's learning loop**
> *Sources: official Curator docs (`https://hermes-agent.nousresearch.com/docs/user-guide/features/curator`) and repo (`https://github.com/NousResearch/hermes-agent`); third-party write-ups (may be version-specific): safeguard.sh (`https://safeguard.sh/resources/blog/how-hermes-agent-learns-memory-skills-session-search-and-background-review`), use-apify (`https://use-apify.com/docs/self-hosted/ai-assistants/hermes-agent/learning-loop-and-skills`), dpsm (`https://dpsm.github.io/agent-harness-anatomy/hermes/`).*
>
> **STATED BY SOURCES:**
> - **No detector or counter**: the model decides what to capture; no confidence score or similarity threshold is documented (third-party).
> - **Four mechanisms**: (1) *system-prompt guidance* (record a skill after a non-trivial workflow, errors overcome, or user correction); (2) *periodic nudges* (defaults: skills every 15 tool-calling iterations, memory every 10 user turns, per example config); (3) *background review* (after a turn, a forked agent replays the conversation to decide whether a skill/memory should be saved or updated, leaving the main conversation untouched, using a tool whitelist); (4) `/learn` (user-requested skill creation from a folder, URL, or pasted procedure).
> - **Skill tool (`skill_manage`) actions**: `create`, `patch` (preferred, targeted), full-content patch/rewrite, `delete`, `write_file`, `remove_file`.
> - **Review signals & preference order**: triggered when the user corrected style or workflow/order, a non-trivial technique or fix emerged, or a loaded skill was wrong/incomplete/outdated. Preference order: patch loaded skill -> patch umbrella skill -> support file -> new class-level skill; told never to delete.
> - **Curator**: maintenance pass running after ~7 days since last run and ~2 hours agent idle. Deterministic phase marks skills stale after 14 days unused and archives after 30 (recoverable archive, never auto-deleted). LLM consolidation phase is OFF by default. Manages only agent-created skills (leaves hand-written and hub-installed skills alone); pinned skills are skipped; dry-run available.
>
> **CAVEATS (stated by third-party sources; may be version-specific):**
> - Writes are on and ungated by default; a review fork can patch hand-written, installed, or pinned skills (pinning protects only against deletion).
> - Optional approval gate exists via `skills.write_approval`.
> - Memory is a frozen snapshot per session, so a bad memory entry affects later sessions until removed.
>
> **OUR INFERENCE:**
> 1. Our offered-retro + staged-proposal model is a deliberately more conservative, tool-agnostic variant of Hermes' loop.
> 2. Bookkeeping files (`discussion.md` / `context.md`) can play the role of the review's input.
> 3. Hermes' Curator maps to our Prune chapter (Chapter 6), and a deterministic unused-for-N-days check would require usage telemetry we do not have in v1 (**OPEN**).
> 4. For distributed harnesses, an approval gate matters much more than Hermes' defaults.

#### The counterweight: growth adds structure, so run it in reverse too
Yesterday's best practices are today's anti-patterns. Because retros and crystallization only add structure, pair them with a periodic pruning pass (see Chapter 6).

#### Future project (parked): automated observer
*Parked for now: Trainer felt an automated observer was too deep in the weeds for v1, and progressive bookkeeping (`discussion.md` / `context.md`) already gives a human-readable record where repetition can be spotted simply by reading—with no schema, hooks, or redaction pipeline. Below is the parked design sketch if revisited later.*
- **Log ownership**: harness-owned JSONL written by hooks/wrapper scripts (uniform schema across tools; thin per-tool shims, same pattern as symlinking `CLAUDE.md` -> `AGENTS.md`) preferred; tool-native transcripts read via adapters as fallback (formats vary by tool and can change; not surveyed here).
- **Normalize & redact at write time**: store **normalized templates**, not raw commands (e.g., `pytest tests/foo/test_a.py -x` -> `pytest <path> -x`) so repeats match. Redact at write time so the log holds only event types, names, normalized templates, exit status, and duration—never secrets, raw file contents, or prompt text. Local by default (a log unsafe to share would block the distributed case).
- **Minimal event sketch**: `{ts, session, event, name, template, exit, ms, repo}`, with `event` in `skill_loaded | script_run | command | user_correction | problem_report` (for unattended runs, a "report problems" tool provides a ready-made breadcrumb source).
- **Repeat rule**: require **three distinct sessions**, not three repetitions inside one loop (a retry loop is not a pattern).
- **Candidate types** *(same observer/log drives both growing and pruning)*:
  | Pattern across sessions | Candidate | Notes |
  | --- | --- | --- |
  | Same normalized command sequence | **Script** | Execution-valued |
  | Same multi-step procedure needing judgment | **Skill** | Judgment-valued |
  | Repeated user corrections | **`AGENTS.md` gotcha** | Always-loaded constraint |
  | Skill never fires, or fires and gets corrected | **Prune proposal** | Feeds Chapter 6 pruning |
- **Sidecar judge & authority**: an out-of-band sidecar judge applies Biwa's rule (*"is this step's value in execution or in judgment?"*) and drafts the artifact using the scaffold script and linter. Output is a branch/PR on the harness repo—the observer **never** touches the live harness.
- **Proposals & gates**: ship with evidence (session refs, lint results); cap volume (e.g., a few per week) to avoid reviewer fatigue/rubber-stamping; enforce the description-budget check as a **hard gate** (any proposal adding description bytes beyond budget must replace or prune something).
- **Trigger-test idea**: draft skill trigger tests from real transcripts (prompts preceding the repeated sequence become should-fire examples).
- **Still open (deferred)**: cadence, candidate types in v1, exact log ownership decision.

**Decision log**
- **Triggers**: offered retro (user-requested or agent-offered after hard tasks/corrections) vs automatic background review fork. Chose: offered retro, never forced and no automatic background writing by default.
- **Input**: tiered (progressive bookkeeping primary when enabled, transcript fallback when off or missing verbatim corrections) vs transcript-only vs bookkeeping-only. Chose: tiered (Tachyon's recommendation, Trainer deferred).
- **Authority**: staged proposal (Tier 1 plan-and-approve for small changes; Tier 2 worktree + PR for larger changes or locked-down environments) vs direct patching with git as undo. Chose: staged proposal only (hard invariant: never write directly to the live harness).
- **Observer**: sidecar observer design (detect/judge/gate over JSONL breadcrumbs) **PARKED** as a future project; progressive bookkeeping fills the near-term gap.
- **Risk**: harness teaching itself bad habits and skill sprawl -> patch-first preference order, do-not-save list, description-budget check, and human approval gate.

### 6. Prune: structure expires
Each model has a "goldilocks zone" of structure, and that zone shifts as models improve—rules that patched an earlier model's gap become drag on a stronger model.
- **Candidates for pruning**: verification rituals, redundant review steps, reasoning scaffolds, fixed process guidance, narrow single-purpose tools, mandatory delegation / fixed sub-agent roles, boosters (`IMPORTANT`/`MUST`/`CRITICAL`), undersized token/time budgets, and outdated rules.
- **How a pruning pass works**: periodically ask of each rule or skill, *"What gap does this patch, and does the current model still have it?"* Measure before and after with evals (both score and cost). Tools like Anthropic's `/doctor prompt-audit` and `/claude-api harness-audit` illustrate the pattern, though our process stays tool-agnostic.
- **Layered instruction conflicts**: add a precedence rule and conflict lint across layers (org library skills vs team vs personal vs `AGENTS.md`), because conflicting instructions force the model to waste reasoning tokens resolving them.
- **Mixed-model caveat**: this guidance is model-specific; a distributed harness serving mixed models may need to keep structure that weaker models still need.

> **Evidence block (stated facts from sources)**
> *Note: numeric figures below are from a toy support-desk benchmark with authors' self-planted anti-patterns, labeled "illustrative" by the authors.*
> - Verification ritual: ~+23% cost with no score gain.
> - Reviewer on every tool call: ~+89% cost.
> - Mandatory delegation: ~+55% cost (and a single agent with skills often outperformed pre-defined specialist sub-agents).
> - "Be extra careful" booster: ~+11% cost.
> - Claude Code removed over 80% of its system prompt for Opus 5 / Fable 5 with no measurable loss on coding evals.
> - Audits reduced cost ~23% on the planted anti-patterns.

**Decision log**
- Pruning pass design (cadence, triggers, and eval threshold): **OPEN**.

### 7. Choose a distribution path: git vs MCP
- Personal harness: skills + scripts in a repo. Simple, offline, testable. Still best for personal development and growth.
- Distributed / centrally administered harness: Skills-over-MCP is a best practice. Benefits: central distribution with no per-machine drift, server-side authz (different teams see different skills), integrity via SHA-256 manifests, large catalogs via partial listing + search-then-fetch.
- Caveats: host support still being implemented; context savings come from catalog policy (what you list), not from MCP itself; MCP tool descriptions also cost context, so wrappers should be few and coarse-grained; scripts inside remote skills are the weak spot (spec treats skill content as untrusted; host-side execution needs per-skill approval).
- Recommended pattern: scripts remain the source of truth (tested locally, runnable in CI); an MCP tool is a thin wrapper over the script for the distributed case; the skill says when/how to use the tool.
- Keep the git repo as source of truth; MCP is a publish target. Clients lacking the extension see ordinary resources.

> **Sidebar — Case study: Tailscale Aperture** (`https://tailscale.com/docs/aperture/skills`, last validated Nov 10, 2026)
>
> **STATED BY DOC:**
> - **Three tiers**: *Personal skills* (belong to one user, created/edited in Chat; admins can turn off for some users), *Library skills* (from an org skills library; admins add sources and decide who can discover each), and *Built-in skills* (ship with Aperture; e.g., *Skill Creator* helps write new skills).
> - **Discover vs add funnel**: users discover what they are granted, then choose which to add to *Your skills* (wide catalog, narrow active set).
> - **Sources & update modes**: Git repos, folders, or sites publishing skills. Update modes: *Reviewed* (default; admin approves each change, users keep last approved version) vs *Trusted* (changes reach users automatically within an hour). Private sources are always reviewed.
> - **Visibility & grants**: *Everyone*, *specific people and groups*, or *Only me* (default, to test before sharing). Nothing is visible until a grant makes it so; grants only add access and cannot hide a skill another grant makes visible.
> - **Skill Activity page**: shows which skills people use and where (telemetry/pruning input).
> - **Delivery & Chat sandbox**: delivered to Chat and any agent connected over MCP (`/v1/mcp`) that supports skills-over-MCP / MCP resources. Chat includes an isolated sandbox environment where skills like *Skill Creator* run code.
> - **Limitations**: tagged devices cannot use skills; private repos only on `github.com`; built-in skills only in Chat; agents need skills-over-MCP/resources support.
>
> **OUR INFERENCE:**
> 1. *Reviewed* vs *Trusted* mirrors the human gate in our crystallization design, applied to the supply chain.
> 2. The Chat sandbox fits "keep executables off every laptop," though the doc does not claim it solves untrusted remote scripts in general.
> 3. Aperture shows personal and centrally managed skills coexisting in one system, matching our split decision.
>
> **WHAT THE DOC DOES NOT SAY:**
> - No context-savings argument (our "catalog policy, not MCP itself" point stands; the discover/add funnel is the closest analog).
> - No auto-proposal or crystallization mechanism.

Sources: https://modelcontextprotocol.io/extensions/skills/overview ; https://modelcontextprotocol.io/seps/2640-skills-extension (SEP-2640, Final, merged 2026-09-13); https://claude.com/resources/articles/skills-over-mcp-tasks-and-more (public beta, Nov 2026); https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/delivering-agent-skills-over-mcp/4562722 ; https://tailscale.com/docs/aperture/skills

### 8. Keep it healthy
Lint skills in CI, catch rot (renamed commands, dead references) through lint and the retro/prune review, and keep secrets out of the harness. Usage telemetry on which skills fire is **optional and deferred** (not in v1; it would come with the parked automated observer).

## Open items for the write-up
- Confirm audience and pain point.
- Minimal core + opt-in packs vs batteries-included default harness.
- Worked example / sample repo layout.
- Description budget number (test ~200 chars hypothesis).
- How to test trigger precision/recall.
- Retro proposal size threshold between Tier 1 (plan-and-approve) vs Tier 2 (worktree/PR), and confirm Biwa's selection rule.
- How the agent decides when to **offer** a retro (what counts as "a bunch of hard tasks or corrections").
- Retro skill format and where it lives.
- How promotion from personal to shared/team layer works.
- Whether to measure retro proposal acceptance rate.
- Pruning pass design and cadence.
- Usage telemetry for pruning (deferred with automated observer).
- Precedence and conflict-lint rule across layered skills.
- Model-specific caveat for mixed-model distributions.

## References
- Lance Martin, *Unhobbling Agent Harnesses* (Dec 8, 2026): https://claude.dev/blog/unhobbling-agent-harnesses/
- Thariq Shihipar, *The New Rules of Context Engineering for Claude 5-Generation Models* (Jul 24, 2026): https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/
- Lauren Tan talk (referenced in `docs/harness/TalkIdea.md`): https://www.youtube.com/watch?v=O_zcc6Xl12g
- Tailscale Aperture Skills documentation (last validated Nov 10, 2026): https://tailscale.com/docs/aperture/skills
- Model Context Protocol Skills Extension Overview: https://modelcontextprotocol.io/extensions/skills/overview
- MCP SEP-2640: Skills Extension (Final, merged 2026-09-13): https://modelcontextprotocol.io/seps/2640-skills-extension
- Anthropic, *Skills over MCP, Tasks, and More* (public beta, Nov 2026): https://claude.com/resources/articles/skills-over-mcp-tasks-and-more
- Microsoft Azure AI Foundry Blog, *Delivering Agent Skills over MCP*: https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/delivering-agent-skills-over-mcp/4562722
- Hermes Agent Curator documentation (official): https://hermes-agent.nousresearch.com/docs/user-guide/features/curator
- Nous Research, *hermes-agent* repository (official): https://github.com/NousResearch/hermes-agent
- safeguard.sh, *How Hermes Agent Learns: Memory, Skills, Session Search, and Background Review* (third-party write-up, may be version-specific): https://safeguard.sh/resources/blog/how-hermes-agent-learns-memory-skills-session-search-and-background-review
- use-apify, *Hermes Agent: Learning Loop and Skills* (third-party write-up, may be version-specific): https://use-apify.com/docs/self-hosted/ai-assistants/hermes-agent/learning-loop-and-skills
- dpsm, *Agent Harness Anatomy: Hermes* (third-party write-up, may be version-specific): https://dpsm.github.io/agent-harness-anatomy/hermes/
