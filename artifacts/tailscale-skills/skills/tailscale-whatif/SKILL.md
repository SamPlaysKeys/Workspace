---
name: tailscale-whatif
description: "Use for Tailscale what-if reports; plan only, never apply."
version: 0.1.0
author: Hermes Agent
license: MIT
related_skills:
  - tailscale-it
metadata:
  hermes:
    tags: [tailscale, dry-run, planning, acl, services]
---

# Tailscale What-If

> **READ-ONLY SUB-SKILL of `tailscale-it`.** Produces a written plan only:
> which apps become Services, how devices would be onboarded, a complete draft
> ACL, and verification results. It never changes a tailnet, a node, or a
> Service. Local report files are the only allowed writes.

## When to use

Sam says "what if", "dry run", "just write it up", "show me the plan", or
asks what ports/apps should move to Services before anything is done. If he
then approves the plan, hand off to the `tailscale-it` skill for execution —
and still require a separate, explicit go-ahead there.

Load `skill_view(name='tailscale-it')` for the mechanics (join flow, Service
vs host:port decision, API shapes, Tailground limits). Its worked example is a
good starting point for the draft policy, but replace the mock IPs and tag
names with values from the real tailnet.

## Hard read-only boundary

**Allowed** (no remote state change):
- Reads on local nodes: `tailscale status --json`, `tailscale serve status
  --json`, `tailscale whoami`, `tailscale debug prefs`, `tailscale version`,
  `tailscale ip -4`, `tailscale serve status`, and reads of local config files.
- `GET` calls: `/api/v2/tailnet/-/acl` (prefer `Accept: application/json`),
  `/services`, `/services/{name}`, `/services/{name}/devices`, `/devices`.
- The two non-mutating POST endpoints `/acl/validate` and `/acl/preview`,
  **only** with the current policy body. They do not save anything.
- Tailground MCP: `policy_reference`, `policy_patterns`, `validate_policy`,
  `check_access`, `reachability_overview`, `run_policy_tests`,
  `compare_policies`, `scaffold_snapshot`. All evaluate mock data only.
- Local writes: the report file, the draft policy, the snapshot, a diff.

**Forbidden** (even if Sam seems to expect it in the same breath):
- `tailscale up`, `set`, `serve`, `funnel`, `drain`, `off`, `clear`, `reset`,
  `login`, `logout` — including "just printing" a real login URL.
- Any PUT/PATCH/DELETE to the Tailscale API, including Service creation,
  host approval, and `POST /acl` (policy replacement).
- Package installs, config edits on remote nodes, SSH sessions that change
  anything.
- `tailground_share_link` with real emails/IPs/hostnames without Sam's explicit
  consent; placeholder data only.
- Printing tokens/client secrets into the report or chat. Reference env vars
  by name only.

If a task can't be answered without one of these, stop and say what you would
need rather than doing it.

## Procedure

1. **Scope the question.** Write down what Sam actually asked: which apps,
   which clients, which nodes, and what "better" means (stable URL, HA,
   fewer ACL rules, no public exposure). Do not invent requirements.
2. **Observe the current state read-only.** Capture nodes/tags/addresses from
   `tailscale status --json`, existing serves from `tailscale serve status
   --json`, Services from `GET /services`, and the live policy from
   `GET /acl`. If a read is unavailable, record the gap; do not guess at live
   state and present it as fact.
3. **Map apps to destinations.** For each app: current exposure, proposal
   (Service vs plain host:port), proposed `svc:` name, ports, candidate tagged
   hosts, client sources, rationale, and migration impact. Apply the decision
   table in `tailscale-it` section 1; call out any reason a Service is the
   wrong tool (UDP, public access, one throwaway dev port).
4. **Design each Service on paper.** Name, `ports` (`tcp:<port>` only), `tags`,
   `autoApprovers.services`, host candidates and their approval path, and an
   `addrs` note (omit on create; both addresses required on update). Mark the
   TailVIP as a placeholder — never invent a real-looking IP as if assigned.
5. **Plan onboarding per device.** Hostname, native device-login flow (describe
   the command, do not run it), tags, which identities need SSH rules, the
   matching port grants, verification steps, and restricted-ACL caveats.
6. **Write the complete draft ACL.** Use the full policy object from `GET /acl`
   as the base when available; otherwise build a complete object from scratch
   and label it as such. Never write a partial policy — `POST /acl` deletes
   omitted sections, so the draft must stand on its own. Enumerate every lane
   in the `tailscale-it` section 4 checklist, with a `tests` counterpart and a
   negative assertion for each new accept.
7. **Verify the draft against Tailground.** Build a mock snapshot that includes
   `users`, `devices`, and a `services` entry for every `svc:` destination.
   Run `validate_policy`, `run_policy_tests`, and `check_access` for the new
   paths. Record errors, warnings, probe gaps, and the not-modeled items
   (`autoApprovers.services`, app connectors, live posture). In tests use the
   mock VIP literal, not `svc:name`. If Tailground is unavailable, write
   `Tailground verification: NOT AVAILABLE (reason)` — never imply a green
   check that did not happen.
8. **Diff against the live policy** if `GET /acl` succeeded: added/removed
   grants, SSH rules, tags, and approvers, with the risk of each change. If the
   live policy was not readable, say so.
9. **Write the report** to `~/.hermes/tailscale/whatif-<slug>-<date>.md` using
   [the template](templates/what-if-report.md), then give Sam a short summary
   in chat. Always include the NO CHANGES MADE attestation.

## Report quality rules

- Separate **observed** facts from **proposed** changes with explicit labels.
  A plan that blurs them is worse than no plan.
- Every proposed rule needs a reason and a client that needs it. No `*:*`
  catch-alls, no "just in case" ports.
- Name the identity that will actually execute any future API calls — the
  Aperture MCP tools run as the `ai` node (`tag:aperture`), not as the control
  box user and not as the stale `aperture-340153` peer.
- A Service is not accessible just because it exists: host advertisement,
  approval, a grant to `svc:<name>`, and client routing are all separate steps.
  Show each in the plan.
- MagicDNS visibility follows ACL reach. If a planned client cannot resolve a
  name in the mock, fix the grant in the draft rather than noting a DNS issue.
- End with open questions for Sam and a proposed execution order that is
  explicitly gated on his approval.

## Pitfalls

- `tag:<name>` in a grant or on a device must exist in `tagOwners` or the
  compile fails; the what-if is where that should be caught.
- Tests targeting a tag no snapshot device carries resolve to "no IP
  addresses" — check the mock, not just the policy text.
- A `tests` source without a grant to the service fails against the VIP even
  when a different source is granted.
- `probeGaps` mean "not exercised", not "denied".
- Do not present a read-only `POST /acl/preview` as a policy push; do not
  present a Tailground result as a live-tailnet guarantee.
