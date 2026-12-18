---
title: "UMA-OS — Speaker Plan (30 min)"
type: Talk
status: Active
slides: "./UMA-OS-deck.md"
tags: [ai, agents, harness, umamusume, talk]
---

# UMA-OS — Speaker Plan (30 minutes)

**Deck:** `./UMA-OS-deck.md` · **Format:** Marp markdown (render with `marp-cli --slides` or VS Code Marp extension)
**Audience:** Developers / engineering-minded crowd with at least a passing interest in AI tooling.
**Goal:** Leave the audience with (1) a working vocabulary for agent harnesses, and (2) one idea they can steal: a character-driven "preview" that replaces post-hoc review with in-loop, productive randomness.

---

## Timing map (30:00 total)

| Time | Section | Deck slides | Purpose |
| :--- | :--- | :--- | :--- |
| 00:00–02:30 | Hook + thesis | 2 slides (Title, Thesis) | Grab attention, promise two takeaways |
| 02:30–05:00 | What is Umamusume | 2 slides | Credibility + cultural hook (TGA 2025) |
| 05:00–07:30 | Harnesses 101 | 1 slide | Shared vocabulary: constitution/skills/scripts/agents |
| 07:30–11:30 | The problem & origin | 4 slides | The naming problem → fun → memory → references vs rules |
| 11:30–14:00 | Why UmaMusume | 1 slide | Honest "why this theme" with alternatives |
| 14:00–18:30 | Initial agents + map + tokens | 3 slides | Roster, star architecture, the bill |
| 18:30–21:00 | Minimal orchestration | 1 slide | Claude research: allow, don't require |
| 21:00–23:30 | Tracen-Lounge | 2 slides | One model, many voices; token savings |
| 23:30–26:00 | Gold Ship + audience question | 3 slides | The interactive beat + adversarial review definition |
| 26:00–28:00 | Gold Ship Preview + results | 3 slides | The core original idea + replication story |
| 28:00–30:00 | Disclaimer + close | 4 slides | Rigor disclaimer, servant vs coworker, encouragement, thanks |

> **Pacing rule of thumb:** 30 min = 26 slides ≈ 70 seconds per slide, minus ~60–90 seconds for the audience question (cap it at 75s to protect the back half). If you run long, cut in this order: Harnesses 101 details → token pricing table → servant-vs-coworker table (keep the one-liner).

---

## Section-by-section script

### 1. Hook + thesis (00:00–02:30)

**Open (verbatim-ish):**
> "This is a talk about a horse girl who lives in my terminal and reviews my code. Before you check out — there are two things I want you to leave with. First, what an agent harness is and why it's the real product of AI development. Second, a technique called the Gold Ship Preview, which changed how I think about reviewing the work my agents do."

- Ask a quick show of hands: "Who here uses AI agents for real work?" (most hands) → "Who has more than two different custom agents?" (fewer) → "Who remembers exactly what each one does?" (almost nobody — *that's the talk*).
- Transition: "That gap — between having agents and knowing what they do — is where this whole story starts."
- Bridge to §2: "Before I get to that gap, though — let me tell you about the game that gave me the cast."

**Do:** big energy, small jokes. **Don't:** apologize, over-explain, or start with definitions.

---

### 2. What is Umamusume (02:30–05:00)

**Key lines:**
- "Umamusume means 'horse girl' — real historical racehorses re-imagined as schoolgirls who train and race. It's basically anime racing Pokémon."
- "And — I promise this is relevant — it won **Best Mobile Game at The Game Awards 2025**, announced December 11, 2025. That's 2025's Game of the Year for mobile games, full stop. It beat Wuthering Waves."
- "Why does a horse girl game belong in an engineering talk? Because character design there is *purposefully simple*. Every girl is a one-note archetype with a real horse's personality behind her. That simplicity is exactly what makes them work as agent personas — a persona you can summarize in one sentence is a persona that fits in a context window."

**Slide beat:** read the archetype list aloud — "the earnest newcomer, the cool strategist, the unhinged chaos gremlin" — pause on "unhinged chaos gremlin" (Gold Ship).

**Do:** keep this section celebratory and fast. **Don't:** explain gameplay mechanics, gacha systems, or lore beyond one line.
- Bridge to §3: "Those characters needed a place to live — so, sixty seconds on what a harness actually is."

---

### 3. Harnesses 101 (05:00–07:30)

**Key lines:**
- "A harness is everything around the model: the files that tell it what this repo is, the skills it loads when relevant, the scripts that force deterministic steps, the agents with their personas and permissions, and a feedback loop."
- "The rule I've landed on after months of this: **judgment goes in prose, determinism goes in scripts.** If a step must run identically every time, script it. If it needs judgment, say what you want and why — not how."
- "And everything pays **context rent**. Skill descriptions are always loaded; bodies load on demand. So the fewer, shorter always-on things you have, the more headroom the model has."

**Do:** table is on the slide; walk it left to right in 60 seconds. **Don't:** dive into MCP distribution details, or the safety baseline — that's a different talk.

---

### 4. The problem & origin (07:30–11:30)

**Story arc — tell it as a story:**

1. **The naming problem:** "I had agents called `general`, `explore`, `scout`, `researcher`. One day I realized I genuinely couldn't tell you which one did what. The label is a noun. Behavior is a verb. Nobody remembers a noun."
2. **The fun motive:** "So I decided to make my dev environment fun. Full stop. If my terminal feels like hanging out with friends, I'll show up — and showing up is 80% of shipping."
3. **The memory motive (the deeper one):** "But the real win wasn't the fun. Once my agents had characters, I never had to re-read their prompts to remember what they did. The character *is* the summary. Gold Ship scouts. I don't need a spec for that."
4. **Why rules fail:** "Dictating behavior is a treadmill. Rules cost tokens in every session. Models outgrow the rules you wrote for the older model. And long rule lists get skipped or contradicted. A persona is a reference — one small, consistent, memorable block — and it *holds* better than a list of dos and don'ts."

**Do:** this is the heart; slow down and be personal. **Don't:** blame the old abstractions, or trash other harness designs — the point is *memory*, not superiority.
- Bridge to §5: "So a reference beats a rulebook — but why a horse-girl reference, specifically? Honestly, I had options."

---

### 5. Why UmaMusume (11:30–14:00)

**Key lines:**
- "I want to be honest that I had options: sci-fi crews (personalities too complex), sports teams (archetypes too fuzzy), generic roles (proven failure). UmaMusume won because the personalities are *purposefully simple*, there are dozens of them, and they're pre-organized by role — strategist, workhorse, caretaker, chaos scout."
- "It's not the only theme that works. It's a theme whose designers already did the harness grammar for me."
- "And look, there are hundreds of games. Yours doesn't have to be a horse girl game. But whatever you pick, pick flat, legible, one-note characters — that's the requirement."

**Do:** show the meta-lesson (archetype grammar) as the actual point. **Don't:** evangelize the game itself.

---

### 6. Initial agents, map, tokens (14:00–18:30)

**Walk the roster table** — read the tiers aloud, and note two things:
- "Persona and model are decoupled: `uma-config.yaml` maps each agent to a capability tier, and I can swap the model underneath without touching her personality or permissions."
- "And the tiers aren't just vibes — they map to real pricing, which we'll spend real money on if we're not careful."

**Draw the star (interactions BEFORE the Lounge):**
- Trainer → Rudolf (the only one allowed to spawn subagents).
- Rudolf → five specialists, each with hard permission locks (`subagent: deny`, read-only where applicable).
- "This is the classic orchestrator pattern. And it's *expensive* — every spawn is a cold context."

**Token usage beat (the honest one):**
- "Every subagent starts cold: fresh prompt + brief + tool results. Cost scales with *spawns*, not difficulty."
- "My first tuning win wasn't better prompts — it was delegating less. The original config was too aggressive; scaling down to haiku/flash-tier models cut token burn by over 85%."
- Read 2–3 prices off the table, emphasize the spread: sonnet-5.5 at $2/$10 vs haiku-5.5 at $0.10/$0.50.

**Do:** keep the star drawing quick — 60 seconds max. **Don't:** read all seven prices; pick the top and bottom of the range.
- Bridge to §7: "That bill is what sent me looking for the research — and the research agreed with my wallet."

---

### 7. Minimal orchestration (18:30–21:00)

**This is the "papers" slide — lean on it:**

- "Recent harness research from Claude — Lance Martin's *Unhobbling Agent Harnesses*, December 2026 — is unambiguous about this."
- "A harness that **required** delegation to a specialist cost about **55% more** than the same harness that **allowed** it. The model found the fact it needed anyway, and the specialist re-looked it up."
- "A reviewer on every tool call: **+89% cost**, zero accuracy gain. Verification rituals: **+23%**, no gain. And a single agent *with skills* often beat a pre-defined specialist team."
- "Read that how you like: **allowing** subagents is a tool. **Requiring** them is a tax."

**Do:** cite the source precisely (claude.dev, "Unhobbling Agent Harnesses", Dec 8, 2026, Lance Martin). **Don't:** overstate — note these are toy-benchmark numbers, illustrative.

---

### 8. Tracen-Lounge (21:00–23:30)

**Key lines:**
- "So I applied it: for ideation and design, I built `tracen-lounge` — a single agent that roleplays the *whole squad* in one context. Rudolf moderates, Biwa calculates, Spe-chan rolls up her sleeves, Creek makes tea, Tachyon dissects, and Gold Ship sets off fireworks."
- "No spawns for discussion. One context. The characters genuinely remember what each other said, because they're all in the same window."
- "Same discussion, fraction of the tokens. And — importantly — the plugin can still spawn real subagents the moment Trainer asks for *execution*. Discussion lives in the Lounge; work goes to specialists. You don't have to pick just one."

**Do:** sell the *coherence* benefit, not just the cost saving — one shared context is often *better* for discussion, not merely cheaper. **Don't:** claim the Lounge replaces subagents entirely — it replaces them *for dialogue*.
- Bridge to §9: "Now let me zoom from the whole squad to one troublemaker — starting with a question for the room."

---

### 9. Gold Ship + the audience question (23:30–26:00)

**Intro Gold Ship (slide 17):**
- "Gold Ship is the scout — read-only, zero edit power, pure chaos. And I started noticing: when Golshi shows up, the work gets *better* — not because she audits it, but because she destabilizes the assumptions it was built on. Wrong questions, absurd shortcuts, elephant-in-the-room energy."
- Pull a quote here if the room is awake: from data/goldship-quotes.json — "Rules were made to be bent into fun little balloon animals."

**The interactive beat — script it (slide 18):**
> "Before the next idea, I need the room. Raise your hand if you know what an **Adversarial Review** is... [scan] ...I'm going to take a few answers, and I promise the definition is coming."

- Collect 2–3 definitions; validate each ("yes, and...").
- Reveal (slide 19): "An adversarial review is a review that *assumes the work is broken* — you or your agent deliberately tries to fail it, find its faults, attack its blind spots. Improvements happen *after* the damage is found."
- **Watch the clock:** cap the question at ~75 seconds — the back half is the tightest part of the talk.

**Do:** genuine participation, zero condescension — people will give good definitions; use them. **Don't:** let the question run past 75 seconds, and don't reveal Gold Ship's trick before the definition lands on slide 19.

---

### 10. Gold Ship Preview + results (26:00–28:00)

**Bridge from the reveal:** "So the adversarial posture buys insight *after* the damage is done. The alternative I actually use buys it *during* the work — delivered by the one character who refuses to think like me, at a lot less than the cost of a second reviewer."

**The idea, clearly:**
- "Instead of assuming the work is broken and injecting faults *afterwards* — the adversarial / vault-injection pattern — let a personality inject **productive randomness during the work**. Assumption-checking embedded in creation, not bolted on after."
- "Call it the **Gold Ship Preview**: a look ahead at the risky paths, delivered by a character whose whole point is to not think like you."

**The evidence (honest version):**
- "I wanted to know if the win came from the *chaos* or just from having an extra reviewer. So I replicated the setup with fewer subagents and the in-loop chaos. Similar results at lower orchestration cost."
- "That's why this is a **low-token alternative** to a vault-injection review: the review isn't a separate pass, so it doesn't cost a separate pass. It's the persona already in context, doing the job as the job happens."

**Do:** flag anecdotal scope plainly — personal-harness evidence, not a controlled eval. **Don't:** overclaim causality; say "signal," not "proof."
- Bridge to §11: "Which brings me to the caveat I promised I'd be honest about."

---

### 11. Disclaimer + close (28:00–30:00)

**The disclaimer, seriously:**
- "I need to be really clear: the Gold Ship Preview is **not** a replacement for red-team exercises, adversarial reviews, or fault-injection testing. If you ship software, you still do those. This is a different way to *think* about how we interact with agents — a complement, not a substitute."

**Servant vs. coworker (one breath):**
- "It's a frame shift: AI as **servant** — you dictate, disagreement is a bug, surprise is failure. AI as **coworker** — you set goals, disagreement is input, surprise is search. The Preview only makes sense if you let the agent be a coworker."
- "And a character is what makes that *safe*: Gold Ship is allowed to be chaos *because* her scope is so tight. Read-only. No edits. Pure opinions."

**The close (memorable last lines):**
> "This won't work for everyone, and that's fine. The only real advice I have is this: **just try things. Follow ideas. Improve your working environment — AI and otherwise.** The biggest win from UMA-OS wasn't tokens or accuracy. It's that I want to open my terminal in the morning. That's what made everything else possible."

**Handoff:** "ありがとう! Questions — or come hang out at the Lounge. ☕"

---

## Delivery notes & gotchas

- **Marp rendering:** `npx @marp-team/marp-cli UMA-OS-deck.md --theme default --output UMA-OS-slides.html` (or `--pptx`). Speaker notes are embedded as HTML comments (`<!-- Notes -->`) for presenter view.
- **Timing discipline:** the audience question is the only *hard* interaction; everything else is optional. If the crowd is dead, skip the show-of-hands and just tell the story — it still works.
- **Facts to get right:**
  - TGA 2025 Best Mobile Game — announced Dec 11, 2025 (Umamusume won; Wuthering Waves was a runner-up highlight).
  - *Unhobbling Agent Harnesses* — claude.dev blog, Lance Martin, published Dec 8, 2026. Numbers: mandatory delegation ~+55% cost, reviewer-every-tool-call ~+89%, verification ritual ~+23%, audits ~-23%.
  - Repo: `github.com/SamPlaysKeys/Uma-Multi-Agent-Orchestration-System` (that's UMA OS). Harness writeup: `wip/harness-creation/writeup.md`.
- **If you run short on time, cut:** token-pricing table details → keeper line "delegating less beats prompting better"; servant-vs-coworker table → keeper line "disagreement is input, surprise is search."
- **If you run long on time, add:** the actual mermaid interaction map from the repo README (show the full architecture with the Lounge and plugin), or a live 30-second demo of `/agent tracen-lounge` banter.
- **Respect IP:** Umamusume is Cygames' IP. The talk is about *your* engineering using it as a theme — keep it non-commercial and respectful. (Repo LICENSE: MIT; fan-project disclaimer in README.)
