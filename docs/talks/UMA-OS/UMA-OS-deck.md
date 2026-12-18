---
marp: true
theme: default
paginate: true
title: "UMA-OS — How building an UmaMusume-themed agent orchestrator evolved my understanding of AI development"
header: "🐎 UMA-OS"
footer: "Sam Fleming · Tracen Academy"
style: |
  section { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
  section.lead h1 { font-size: 2.4em; margin-bottom: 0.2em; }
  section.lead h2 { font-size: 1.2em; font-weight: normal; opacity: 0.85; }
  section.tight li { margin: 0.25em 0; }
  blockquote { opacity: 0.85; font-style: italic; }
---

<!-- _class: lead -->

# 🐎 UMA-OS

## How building an UmaMusume-themed agent orchestrator evolved my understanding of AI development

Sam Fleming · ~30 min talk

<!--
Notes: Open with a one-liner: "This is a talk about a horse girl who lives inside my terminal and reviews my code." Set the tone: playful but with a real thesis underneath.
-->

---

# The one-line thesis

> Making your dev environment **fun** makes it **better** — and a fictional character can be a better specification than a bullet list of rules.

<!--
Notes: Promise the audience two things before you leave: (1) what a "harness" is and why it matters, (2) a technique called the "Gold Ship Preview" that changed how I think about reviewing agent work.
-->

---

# What is Umamusume?

- **Umamusume: Pretty Derby** — Cygames' horse-girl media franchise: real historical racehorses reimagined as schoolgirls who train, race, and chase their dreams.
- A gacha/training sim that quietly became a **cultural phenomenon** in Japan.
- **🥇 Best Mobile Game — The Game Awards 2025** (announced Dec 11, 2025), beating heavy hitters like Wuthering Waves.
  - *i.e., 2025's Game of the Year for mobile games.*
- Launched globally in 2025 — the year it finally came West.

<!--
Notes: The award is the hook for normies. One slide, big energy. If the crowd knows the game, let them cheer. Don't linger — we're here for the engineering.
-->

---

# Why Umamusume, not "just a theme"

Character design is **purposefully simple**:

- Each girl is a readable archetype: the earnest newcomer (Special Week), the cool strategist (Biwa Hayahide), the unhinged chaos gremlin (Gold Ship).
- Each is modeled on a **real horse** with a distinct personality — so the persona comes pre-written, consistent, and legible.
- Simple personalities = **easy to describe in a few lines** = fits a context budget.

<!--
Notes: Key insight to plant early: the characters have one note, and that's the feature. You can summarize any of them in a sentence, and a model can hold that in context forever.
-->

---

# Quick primer: what is an AI development harness?

The glue around the model that turns "ask a chatbot" into "run an agent":

| Layer | Role |
| :--- | :--- |
| **Constitution** | `AGENTS.md` — what the repo is, gotchas, boundaries |
| **Skills** | lazy-loaded procedural memory — *when/how* to do things |
| **Scripts** | deterministic muscle — the *what* that must run identically |
| **Agents** | personas + permissions + model routing |
| **Feedback loop** | retros, pruning, learning from real work |

> Judgment goes in prose; **determinism goes in scripts**.

<!--
Notes: From my harness writeup (wip/harness-creation/writeup.md). Keep this at 60 seconds. The audience doesn't need mastery — they need the vocabulary: constitution, skills, scripts, agents.
-->

---

# The problem this talk is about

My harness had agents with names like:

- `general`
- `explore`
- `scout`
- `researcher`

...and **I could not remember what any of them did.**

The label is a noun. Behavior is a verb. Nobody remembers a noun.

<!--
Notes: Personal admission — this is the emotional core. When you have five agents and all of them could "look at files," the names collapse into meaninglessness. The label describes nothing about how the agent behaves under pressure, what it will and won't do, or when to reach for it.
-->

---

# The origin of UMA-OS

Two motivations, in order of discovery:

1. **Make it fun to develop.** If my terminal feels like hanging out with friends, I'll show up. The gacha pulls, the banter, the dropkicks.
2. **Make the agents memorable.** Names like "general" vanish. Names like "Gold Ship" refuse to.

> Started as a way to make development *fun*. Became a way to make development *clearer*.

<!--
Notes: The fun came first and is honest — but the deeper need emerged fast: memory. Once agents had characters, I stopped needing to re-read their prompts every time. The character *is* the summary.
-->

---

# Dictating behavior is a losing game

Writing rules for an agent is a treadmill:

- Rules must be loaded into context ⇒ **they cost tokens every single session.**
- Long rule lists get skipped, contradicted, or forgotten.
- Rules patch weaknesses that **models outgrow** — yesterday's fix is today's drag. *(Structure expires.)*
- The model ends up spending reasoning tokens **resolving conflicting instructions.**

<!--
Notes: This maps 1:1 to my harness writeup's core principles: say what you want and why, not how; structure expires; context budget is finite (skill descriptions are always loaded, bodies load on demand).
-->

---

# A reference of behavior beats a list of dictates

Give the agent a **reference**, not a rulebook:

- "You are Gold Ship. Chaos theorist. Finds the elephant in the room. Never edits files." ≈ **20 tokens.**
- vs. "Always double-check edge cases. Consider unusual approaches. Point out problems. Do not modify…" ≈ 200 tokens, and easier to ignore.

When the reference is **tightly scoped**, it:

- ✅ **Reduces context** — a persona compresses dozens of rules.
- ✅ **Increases consistency** — the same character shows up every session.
- ✅ **Increases honesty** — a well-drawn character stays in character.

<!--
Notes: This is the core engineering claim of the whole talk. Anthropic's own guidance agrees: give the model the goal and reasons, avoid boosters, keep structure minimal. A persona is an elegant way to encode *judgment-adjacent* behavior with tiny token cost.
-->

---

# Why UmaMusume specifically? (There were options.)

I had plenty of themes on the table:

- ❓ Generic "roles" — the failed status quo I just described
- ❓ Fictional sci-fi crews (Aliens, Star Trek) — fun, but personalities are **complex, conflicted** people
- ❓ Sports teams / D&D parties — better, but the archetypes are fuzzier

**UmaMusume won because:**
- The personalities are **purposefully simple** — engineered to be readable, like their horse inspirations.
- There are **dozens** of them — one per agent, plus guests.
- They're **already organized** by role: the strategist, the workhorse, the caretaker, the chaotic scout.

> A fictional character is a **compressed reference** for behavior.

> It's not that UmaMusume is the only option. It's that the design was **already a harness grammar.**

<!--
Notes: Be honest here — this is not a "my thing is objectively best" slide. It's a "here is why my weird choice was actually principled" slide. The audience should leave able to pick their own theme. Simple, flat, legible archetypes — that's the requirement.
-->

---

# Initial agent forming

From nameless roles to named racers:

| Agent | Uma | Capability tier | Model (Aperture preset) |
| :--- | :--- | :--- | :--- |
| `symboli` | 👑 Symboli Rudolf | orchestrator | claude-sonnet-5.5 ($2/$10) |
| `tracen-lounge` | ☕ the club room | orchestrator | claude-sonnet-5.5 ($2/$10) |
| `biwa` | 👓 Biwa Hayahide | fast_triage | claude-haiku-5.5 ($0.10/$0.50) |
| `golshi` | 🚢 Gold Ship | scout | deepseek-v4.1-flash ($0.30/$1.20) |
| `spe-chan` | 🍠 Special Week | workhorse | mistral-large-4 ($0.70/$2.10) |
| `super-creek` | 🍵 Super Creek | debugger | gemini-3.8-flash ($0.75/$3.75) |
| `tachyon` | 🧪 Agnes Tachyon | researcher | glm-5.3 ($1.40/$4.40) |

Persona **decoupled** from model: who she is ≠ which LLM powers her.

<!--
Notes: Big idea here: persona and capability are separate axes. You can swap the model under an agent without touching her personality or permissions (uma-config.yaml + configure.py). The roster maps: orchestrator/workhorse/debugger/researcher/fast_triage/scout tiers.
-->

---

# The map of interactions — before the Lounge

```
                    ┌─────────────────────┐
                    │   Trainer (you)     │
                    └──────────┬──────────┘
                               │ autonomous dispatch
                               ▼
                    ┌─────────────────────┐
                    │  👑 symboli         │  Lead orchestrator
                    │  (plans & delegates)│
                    └──┬───┬───┬───┬───┬──┘
                       │   │   │   │   │
        ┌──────────────┘   │   │   │   └──────────────┐
        ▼                  ▼   ▼   ▼                  ▼
   ┌─────────┐      ┌─────────┬─────────┬─────────┬─────────┐
   │ 👓 biwa │      │ 🚢 golshi │ 🍠 spe-chan │ 🍵 super-creek │ 🧪 tachyon │
   │ triage  │      │  scout    │  implement  │  debugger    │  research │
   └─────────┘      └─────────┴─────────┴─────────┴─────────┘
```

One brain (Rudolf) spawns five specialists per mission.

<!--
Notes: This is the pre-Lounge architecture: Rudolf plans, delegates via subagent to the five specialists, each with locked permissions (only Rudolf can spawn subagents; all five deny subagent themselves). Draw the star — a hub and five spokes. This is the architecture that costs tokens and latency per hop.
-->

---

# Token usage — the bill for that star

Every dispatch is **context re-loaded**:

- Each subagent starts **cold** — fresh system prompt + task brief + tool results.
- Orchestration turns → summaries → **handoff overhead** per hop.
- Cost scales with the *number of spawns*, not the difficulty of the task.

Real numbers from the Aperture preset (per 1M tokens, input/output):

- orchestrator claude-sonnet-5.5: **$2.00 / $10.00**
- researcher glm-5.3: **$1.40 / $4.40**
- workhorse mistral-large-4: **$0.70 / $2.10**
- scout deepseek-v4.1-flash: **$0.30 / $1.20**
- fast_triage claude-haiku-5.5: **$0.10 / $0.50**

> The first tuning win wasn't prompts — it was **delegating less**.

<!--
Notes: Mention honestly: early config was too aggressive (Opus/Sonnet everywhere) and got scaled down >85% token burn reduction. The lesson: cost is dominated by how often you spawn, not just which model. Data from .local/Aperture_Cost_List.md and the uma-config.yaml preset.
-->

---

# Minimal orchestration — allow, don't require

Recent harness research from Claude (claude.dev blog, *Unhobbling Agent Harnesses*, Dec 2026):

- A harness that **required** delegation to a specialist raised cost **~55%** vs. the same harness that **allowed** it.
- A reviewer checking every tool call: **+89% cost**, no accuracy gain.
- Verification rituals: **+23%** cost, no score gain.
- A single agent **with skills** often *outperformed* a pre-defined team of specialist sub-agents.

> **Requiring** subagents is a tax. **Allowing** them is a tool.

<!--
Notes: This is the moment the talk gets its spine. Cite: Lance Martin, "Unhobbling agent harnesses," claude.dev, Dec 8, 2026. Key line to emphasize: "requiring Claude to send fact-finding to a specialist, rather than just making one available, raised cost per ticket by ~55%." The model delegates when it makes sense — you don't force it.
-->

---

# Enter the Tracen Club Lounge ☕

The `tracen-lounge` agent: **one model roleplaying as the whole squad.**

- A single session where Rudolf moderates, Biwa calculates, Spe-chan rolls up sleeves, Creek comforts, Tachyon dissects, Golshi detonates the conversation.
- No subagent spawns for pure discussion — the *characters* do the work in one context.
- The plugin can still dispatch real subagents (`spe-chan`, `super-creek`) when Trainer asks for **execution**.

> A round-table that never has to walk to the other end of campus.

<!--
Notes: The Lounge is the architectural answer to the star map from earlier: for brainstorming/design/ideation, spawning five agents is overkill — one context roleplaying five voices costs a fraction. AGENTS.md of the repo literally says tracen-lounge is "specifically designed to impersonate/simulate multiple Umamusume voices in a single session ... as a way to reduce token usage."
-->

---

# Token savings: Lounge vs. subagent round-table

| | 5 subagents (old) | 1 Lounge (new) |
| :--- | :--- | :--- |
| System prompts | 5+ (each cold) | 1 |
| Contexts | 5 separate | 1 shared |
| Handoff summaries | every hop | never |
| RNG spice | 😴 | 🎲 cameos & drop-ins |

**Same discussion. A fraction of the tokens. More fun.**

<!--
Notes: The honest framing: the Lounge trades *parallelism* for *density*. For ideation you don't need parallel — you need coherence. One shared context means all six girls actually remember what each other said. That's not just cheaper, it's often better — the same context-allocation argument Claude's research makes for folding subagents into the main loop.
-->

---

# Narrow in: Gold Ship 🚢

Of all six, one keeps breaking the slide deck. **Gold Ship.**

- Canon: the prankster diva horse. "Rules were made to be bent into fun little balloon animals."
- In UMA-OS: the **read-only chaos scout** — `glob`, `grep`, zero edit power.
- Her job: lateral thinking, finding the file nobody remembered, pointing at the elephant in the room.

```
"Logic? Common sense? Those are just heavy ankle weights
 holding back your inner wild horse!"
                         — Gold Ship, debating Biwa Hayahide
```

<!--
Notes: Gold Ship is the scout: deny edit, deny shell, deny subagents — pure glob/grep/read. But her *persona* does something the permissions can't: she destabilizes the conversation productively. That's the next slide. Pull a quote from data/goldship-quotes.json: "Rules were made to be bent into fun little balloon animals." / "If you don't look ahead, you'll trip over your own feet! But if you look too far ahead, you'll walk right into a telephone pole!"
-->

---

# 🎤 Question for the audience

> **What is an "Adversarial Review"?**

Take 3 answers. No wrong answers. Then:

> An **adversarial review** is a review that *assumes the work is broken* — an actor deliberately tries to break it, find its faults, attack its blind spots.

<!--
Notes: THE audience interaction of the talk. Give it 60–90 seconds. Collect 2–3 answers, validate them, then reveal the definition. The contrast you're setting up: adversarial review = assume broken → find faults. Gold Ship Preview = *don't assume anything* → inject productive randomness *during* creation instead of attacking after.
-->

---

# Adversarial Review — definition slide

**Adversarial Review (n.)** — a review posture in which a reviewer:

1. **Assumes the work is broken** — starts from suspicion, not trust.
2. **Deliberately attempts to fail it** — attack edges, inject faults, find the crack.
3. **Reports faults after the fact** — improvements are identified *after* the work is done.

Common shapes: red-teaming, fault injection, "vault injection" reviews, strict code audit passes.

**Cost position:** a separate, *additional* pass — extra tokens, extra latency, extra human attention.

<!--
Notes: This is where you define the term the audience just tried to define. Note the cost position line — adversarial review is *additive*: you finish the work, then you pay for a pass to attack it. Keep the definition crisp; the next slide proposes the alternative.
-->

---

# The Gold Ship Preview 🚢 — an alternative posture

Rather than *assuming broken* or *adding faults afterwards* to find improvements:

> Let the character of Gold Ship **inject productive randomness into the interaction** — during the work itself.

- Not a hostile auditor. A **chaotic collaborator**.
- She asks the "wrong" question that is secretly right. Suggests the absurd path that turns out shortest.
- Productive randomness **during creation** — not fault injection **after** it.

> It started as more *fun*. It turned out to also produce **better results.**

<!--
Notes: State the mechanism plainly: Gold Ship's persona is calibrated destabilization. She breaks assumptions in the *process*, so the work never hardens around a wrong assumption in the first place. This is the "Preview" — a look ahead at the risky paths, embedded in the creation loop rather than bolted on after.
-->

---

# Testing the idea — fewer subagents, similar results

The hypothesis: *"Is the win from Gold Ship's randomness, or just from having more reviewers?"*

**Experiment:** replicate Gold Ship's contribution using **fewer subagents** — the chaos baked into the review loop, not a dedicated auditor.

**Result:** similar quality outcomes at lower orchestration cost.

- Randomness ≠ noise: it *searches* the space of assumptions.
- A single chaotic voice inside the loop ⇒ same coverage as an extra reviewer, without the spawn tax.

> Fewer agents. Same results. **The character was doing the work, not the count.**

<!--
Notes: Be honest about scope: this is anecdotal, personal-harness evidence, not a controlled eval — same caveat Claude's own toy-benchmark numbers carry. But the signal was repeatable: shrink the review team, keep the chaos in-loop, results hold. Which makes Gold Ship Preview a *low-token alternative* — see next slide.
-->

---

# Why this is cheap: a low-token alternative to vault-injection review

- A "vault injection" review = inject faults *afterwards* to expose improvements. Powerful, but **additive cost**: a whole extra pass, fresh contexts, orchestration.
- Gold Ship Preview = productive randomness **during the creation process**, at **zero extra spawns**.
- Usage collapses because there's **no separate review to run** — it's part of how the work happens.

> Same signal, **lower token cost**, integrated into the loop that's already running.

<!--
Notes: The key word: *during*. Adversarial/vault-injection reviews buy insight with a second pass. The Preview buys comparable insight with a persona that's already in context. This is the "low-token alternative" claim — cheaper because the review happens as the work happens, not after.
-->

---

# ⚠️ Disclaimer — what this is NOT

The Gold Ship Preview is **not** a replacement for:

- 🛡️ **Red-team exercises** (deliberate security attack)
- 🔬 **Adversarial reviews** (assume-broken audit)
- 🧪 **Vault-injection / fault-injection testing** (post-hoc failure hunting)

It's a **different way to think about how we interact with agents** — and it's one tool in a toolbox that still contains all of the above.

> Fun is not a substitute for rigor. It's a *different axis*.

<!--
Notes: This slide exists so the talk doesn't accidentally teach people to skip security review. Gold Ship Preview is a *complementary posture* for day-to-day work quality — not a hardening technique. Say it plainly: if you ship software, still do the red team.
-->

---

# AI as servant vs. AI as coworker

Two mental models:

| | Servant 🤖 | Coworker 🤝 |
| :--- | :--- | :--- |
| You say | "Do X" | "Here's the goal; push back" |
| Disagreement | bug | **feature** |
| Surprise | failure | **input** |
| Randomness | noise | **search** |

The Gold Ship Preview only makes sense if you let the agent be a **coworker** — allowed to be wrong, silly, and occasionally right in a way you weren't.

<!--
Notes: This is the philosophical payoff. The same randomness an adversarial reviewer spends tokens to manufacture, a coworker gives you for free — because you've granted them the standing to be unpredictable. Personas are what make that standing legible and safe: Gold Ship is *allowed* to be chaos because her scope is so tight.
-->

---

# Will this work for you? Maybe not. Try it anyway.

- This approach **won't work for everyone** — themes are taste, and models differ.
- The real takeaway isn't Umamusume. It's:

> **Just try things. Follow ideas. Improve your working environment — AI and otherwise.**

- Your harness should be *fun to be in*, or you will stop being in it.
- A good environment is one you keep improving on purpose — with retros, pruning, and a little bit of chaos.

<!--
Notes: End on the human point: the biggest win wasn't tokens or accuracy — it was *wanting to open the terminal*. That's what made the rest sustainable. Encouragement: pick your own theme, keep the characters one-note, keep the scope tight, and let the randomness be productive. Also point at AGENTS.md workspace rules: retros, pruning, progressive bookkeeping — this talk's philosophy in repo form.
-->

---

<!-- _class: lead -->

# ありがとう! Thanks, Trainer!

**Resources:**
- Repo: `github.com/SamPlaysKeys/Uma-Multi-Agent-Orchestration-System`
- Harness writeup: `wip/harness-creation/writeup.md`
- Read: *Unhobbling Agent Harnesses* — claude.dev blog (Dec 2026)
- Play: *Umamusume: Pretty Derby* — Best Mobile Game, The Game Awards 2025 🏆

**Q&A — or come hang out at the Lounge. ☕**

<!--
Notes: Close warm. Invite questions. If someone asks "why not just use emoji prompts?" — answer: you can, but a coherent character *world* gives you consistent cross-session behavior, guest drop-ins, and the ability to swap personas without rewriting rules. It's a system, not a trick.
-->
