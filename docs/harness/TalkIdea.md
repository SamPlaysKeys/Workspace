# Ideas
## References
https://claude.dev/blog/unhobbling-agent-harnesses/
https://www.youtube.com/watch?v=O_zcc6Xl12g

## Concepts
Harnesses are most effective when they are made by the person using them.
You know best what fits your work
Anything done 3 times is worth automating
Documentation doesn't mean communication
Say what you want, not how you want it done.
Context is more important than memory
Skills are fine, but scripts are better
Build the workflow, not the tools.
Anything scriptable should be scripted.
Review beats generation.


# Rough Outline idea
Title slant: "Trust the Agent, Not the Slop" — Building a Harness That Survives Contact with Code Review

The Hook (5 min) — from Lauren Tan's talk
11,000 agent-written PRs/month at ~0.5% revert rate — the number that breaks brains
Her thesis: trust comes from guardrails encoded in code (lint, types, banning useEffect), not more instruction prose
The reframe you're teaching: her scale isn't the lesson — the verification loop is

Harness 101 — what a harness actually is (10 min)
The pipe: task → sandbox → agent → diff → review gate → merge
Claude Code: -p print mode (one-shot, non-interactive, skips all dialogs) vs PTY REPL; --permission-mode acceptEdits as the narrow opt-in
Codex: exec --sandbox workspace-write (sandboxed auto-approve) vs --dangerously-bypass-approvals-and-sandbox (never in a demo)
Isolation as the real safety layer: worktrees, containers, clean git status before launch — the CLI sandboxes are not enough

Code quality — encode it, don't request it (15 min)
The 70%-of-tokens-go-to-verification insight, applied at human scale
Where quality standards live: AGENTS.md / CLAUDE.md point to rules; lint + types + CI enforce them
Quality gates that actually move the needle: tests before merge, banning patterns (not APIs — use-case-specific), diff-size caps
Demo beat: one sloppy agent PR through a guardrail'd pipeline vs an unguarded one

Manual review — the human is the gate, not a rubber stamp (10 min)
The two review layers: process review (did the agent do something wild? read the diff) and product review (is this the right change?) (1/2)
Practical rules: never blind-Enter approval on a timer; read the prompt before answering it; git diff review before commit, review after too
Your lab protocol as the exemplar: narrow task prompts, clean git status pre-launch, targeted tests, human confirmation before broad commits

Skills vs scripts — the framework (15 min)
Scripts: deterministic, zero-token, perfect for fixed mechanics (fetch, format, lint, test runner) — no_agent jobs, --script
Skills: procedural memory, loaded only when relevant — for judgment-bearing procedures (review checklists, debugging method, deploy rituals)
Decision rule: "does this step's value come from execution or from judgment?" Mechanics → script; judgment → skill
Real examples from your own stack: miniflux digest mechanics vs review procedures

Close the loop (5 min)
The punchline (video's): automating a slop-producing loop just produces more slop — fix the codebase first
Your twist: agent scale is a force multiplier on your quality bar — get the bar right, then turn on the volume
Q&A
