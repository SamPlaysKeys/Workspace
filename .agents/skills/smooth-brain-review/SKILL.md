---
name: smooth-brain-review
description: Manual only. Read-only fresh-eyes code review by a congress of context-free subagents, cross-examined and reconciled against stated intent. Invoke only via @smooth-brain-review.
# Intentional: hides skill from auto-invocation due to high token cost; see README.md.
disable-model-invocation: true
---

# Smooth Brain Review

<objective>
Review code without assumptions. Separate what the code **does** from what we **believe** it does. Use a congress of context-free subagents, each with a different viewpoint, so no single reader's bias or the conversation's prior beliefs can anchor the result.
</objective>

## Guard (read first)
- **Never self-invoke and never suggest this skill unprompted.** It runs only on an explicit user request.
- **Read-only.** Never write to the target. The only permitted write is the single review file in Step 7, and only when an output location was requested or confirmed. (Verifiers may run code, but only under the temp-directory rule in Step 4.)
- **Fix nothing.** Findings may carry a one-line "direction" hint; do not edit reviewed code.
- Stay in scope. Surface unrelated issues as findings; never act on them.

## Triggers
Manual only. Examples:
- `@smooth-brain-review` / "let's do a smooth brain review of `<target>`"
- "... and save the output to `<path>`" (see Output request)
- Modifier: `quick` (3 delegates instead of 6)

Because "smooth brain" is also a slow-mode trigger in `troubleshoot`, this skill requires the word **review**.

## Step 1 — Parse the request
Extract three things from the user's message:

1. **Target**
   - Default: "any code" — the files, directories, or area the user names. If none is named and the area is ambiguous, ask once.
   - Directed forms: a diff (`git diff A...B`), a branch (vs. its merge base), or a PR (`gh pr diff <n>`).
2. **Output request** (optional): a phrase like "save to / write to / output to `<path>`".
   - A path ending in `.md` is used exactly as written.
   - Any other path is a directory: write `<dir>/YYYY-MM-DD-<slug>.md`.
   - Expand `~`. Create missing parent folders. Never silently overwrite: if the file exists, add a numeric suffix.
   - **A stated output path is the approval for the write.** Do not ask again at the end.
   - No path given: chat only, with an end-of-report offer to write to `docs/reviews/` (default location).
3. **Mode**: `full` (default) or `quick`.
4. **Subagent / model** (optional): the user may name a subagent type and/or a model for the delegates and verifiers (e.g. for cost saving). Default is the `explore` subagent with its default model. Pass a model only if the user names one, and resolve its exact `providerID/modelID` with the models tool; never guess it. The subagent must be read-only.

### Reset declaration
Write down (privately, for Step 5) the beliefs being set aside: stated intent, PR title/description, commit messages, earlier conclusions in this conversation, and any "this was fixed / tested / unused" claims. **None of this goes to any delegate or verifier.**

## Step 2 — Cost gate (always confirm before launch)
### Pre-gate check: is the target in a git repo?
Before printing the plan, run `git -C <target dir> rev-parse --is-inside-work-tree` (read-only). Diff, branch, and PR targets are git by definition and skip this check.
- **Inside a repo:** continue. Note the repo root and branch for the plan.
- **Not a repo:** do not launch. Say so plainly in the plan, and ask the user to confirm the target is what they intended (a non-repo directory is often generated output, a backup, or a scratch area that may hold secrets or logs). Proceed only on an explicit "go" that acknowledges this. Delegates then list layout with `ls`/`find` instead of `git ls-files`.

This check does not scan contents. It is only a prompt to confirm.

Resolve the target and print a short plan, then wait for an explicit "go":

```
Smooth Brain Review
Target:   <resolved target: paths, or diff/branch/PR refs>
Repo:     <git repo root @ branch | NOT A GIT REPO — confirm target>
Roster:   6 delegates (Smooth Brain, Skeptic, Saboteur, Gatekeeper, Operator, Maintainer)
          [quick: 3 — Smooth Brain, Skeptic, Saboteur]
Then:     adjudication wave (~1 verifier per High/Critical or single-lens finding, cap 8)
Estimate: ~6 + up to 8 subagent runs
Agent:    <subagent type, and model if one was requested | explore, default model>
Output:   <resolved file path | chat only>
Proceed?
```

Echo the **resolved** output path so typos are caught before tokens are spent. One "go" approves both the launch and the file write.

## Step 3 — Convene the Congress
**Read `references/lenses.md` before Step 3** for the withheld-material rules, delegate rules, output schema, and lens charters.

Spawn all delegates **in parallel** using the `explore` subagent (read-only by construction), or the subagent/model the user requested in Step 1. Each delegate starts with a fresh context. Verifiers in Step 4 use the same subagent and model.

### Neutral brief (identical for every delegate)
Contains only:
- The target: file/directory paths, or the exact read-only command to view the diff (`git diff A...B`, `gh pr diff <n>`). If a delegate cannot run commands, inline the diff instead, chunked by file.
- The withheld-material rules, delegate rules, output schema, and that delegate's lens charter (from `references/lenses.md`).
- A note on paths: quote or escape any path containing spaces in commands (e.g. `"/path/Personal Projects/x"`, or `\ ` inside `set rtp+=`).

It must **not** contain: intent, PR/commit text, ticket links, prior findings, or anything from this conversation.

## Step 4 — Deliberation
**Read `references/adjudication.md` before Step 4** for verifier eligibility, temp-directory execution rules, and main-agent severity re-rating.

Main agent processes the delegate output:
1. **Cluster and dedupe** findings by location and claim.
2. **Convergence:** a finding raised by 2+ lenses gains confidence; record which lenses.
3. **Contested:** where lenses disagree, keep both positions side by side.
4. **Adjudication wave:** spawn fresh, context-free verifiers in parallel per `references/adjudication.md` (cap 8).
5. **Severity re-rating:** set final severities yourself per `references/adjudication.md`.

## Step 5 — Reconcile
Compare the Smooth Brain summary against the beliefs set aside in the reset declaration (stated intent, PR text, prior claims). Report each mismatch: what was believed, what the code does, evidence.

## Step 6 — Chat report
Fixed structure:
1. **Scope & roster** (target, mode, delegates, verifier count)
2. **What this actually does** (Smooth Brain summary)
3. **Intent vs reality** (Step 5 mismatches)
4. **Confirmed findings** — by severity; each with `file:line`, evidence, lenses that agreed, one-line direction hint
5. **Contested / unverified**
6. **Rejected** (count only, plus a one-line reason pattern if useful)
7. **Closing:** if no output path was given, ask: *"Want this written up to `docs/reviews/`?"* If one was given, state the path written (Step 7).

## Step 7 — Write the review file (only if approved)
Approved means: an output path was given in the trigger (Step 1), or the user answers yes to the closing prompt.

1. Read `templates/review.md` (next to this file) and fill it from the report. Do not invent new sections.
2. Resolve the path per Step 1 (default for the closing-prompt case: `docs/reviews/YYYY-MM-DD-<slug>.md`).
3. Only the main agent writes, once. Delegates and verifiers never write.
4. Confirm the final path in chat.
