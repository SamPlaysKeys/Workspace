# Delegate Lenses, Rules, and Output Schema

Read this file before **Step 3 — Convene the Congress** and include the applicable rules, schema, and lens charter in each delegate's neutral brief.

## Repo layout vs. withheld material

Delegates **may list the repo layout** (`git ls-files`, `ls`, `find`, glob) so they can tell whether files such as `plugin/`, tests, CI, or config exist. Listing names is allowed; **reading the withheld material is not.** State this explicitly in the brief:

- Do not open or read README files, CHANGELOGs, docs, help files, prior reviews, or any other file that states intent. Their names may appear in a listing; do not read them.
- Do not read commit messages or PR text (`git log`, `git show`, `gh pr view`).
- Read only the target files and what is needed to confirm what exists around them.

## Rules for every delegate

- Do not assume intent. If behavior looks deliberate, report it as **undocumented behavior**; do not excuse it.
- Verify before claiming. Cite `file:line`. Mark each claim *verified* (read the line / ran a read-only command), *inferred*, or *assumed*.
- Read-only: never edit, create, or delete files.
- Report what you could not verify.
- Do not stop at the first finding.

## Output schema (each finding)

`severity (Critical|High|Medium|Low) | file:line | claim | evidence | confidence (verified|inferred|assumed) | could-not-verify`

## Lens charters

| Delegate | Charter |
|---|---|
| **Smooth Brain** | Plain-language only: what does this code actually do, step by step? No judgment, no intent, no fixes. Output a short summary plus a list of anything you could not explain. This is the blind read. |
| **Skeptic** | Logic and correctness: edge-case inputs, off-by-ones, wrong conditions, type/null surprises, wrong assumptions baked into branches. |
| **Saboteur** | Failure paths: errors, partial failure, retries, timeouts, idempotency, "what if this runs twice, or never, or half-way". |
| **Gatekeeper** | Security and trust boundaries: untrusted input, injection, secrets, permissions, data exposure. |
| **Operator** | Hidden dependencies: environment, ordering, shared state, config, other files, deploy-time and runtime surprises. |
| **Maintainer** | Newcomer's view: readability, naming, "what would I be afraid to change", and omissions (missing tests, docs, handling). |

`quick` runs Smooth Brain, Skeptic, and Saboteur only. **Smooth Brain is mandatory in every mode.**
