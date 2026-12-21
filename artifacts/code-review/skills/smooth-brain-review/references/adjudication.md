# Adjudication Wave and Severity Re-Rating

Read this file before **Step 4 — Deliberation**.

## Adjudication wave

Spawn fresh, context-free `explore` verifiers (or the user-requested read-only subagent/model from Step 1) in parallel to try to **refute** each of these:

- every High/Critical finding;
- every single-lens finding;
- every **convergent finding where all agreeing lenses marked it `inferred` or `assumed`** (agreement between guesses is not evidence); and
- any finding where the delegates disagree on severity by two or more levels.

A verifier gets only the claim, the cited location, and the target access method, and must cite code evidence to refute.

- **Verifiers may run code** to test a claim (e.g. a headless runtime, a script, a test), under these rules:
  - Run only inside a temp directory (the environment's designated temp dir if one is given, otherwise a fresh `mktemp -d`). Copy or reference target files; do not run anything that writes into the target.
  - Never create, edit, or delete files in the target, and leave no build artifacts, caches, or lockfiles there.
  - Quote or escape paths containing spaces.
  - Report the exact command and output as evidence.
- **Confirmed** = survived refutation. **Refuted** = dropped, but counted. **Inconclusive** = moved to "Contested / unverified".
- Cap at 8 verifiers; if more findings qualify, batch by file.

## Severity re-rating (main agent)

Delegates tend to inflate severity (e.g. "no tests" as High). After adjudication, set the final severity for each confirmed finding yourself, judging real-world impact, likelihood, and the size and nature of the target. Where it differs from the delegates' rating, keep the final rating and note the change and reason briefly (e.g. "High → Low: 30-line plugin"). Use the final rating in the report and file.
