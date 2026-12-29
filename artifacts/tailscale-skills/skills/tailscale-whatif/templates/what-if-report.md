# Tailscale What-If — <scenario>

**Mode:** PLAN ONLY — no changes made to any tailnet, node, or Service.
**Requested by:** <who>
**Date:** <date>
**Question:** <the actual ask, in one or two sentences>

## 1. Executive summary

<3-5 lines: the shape of the proposal, the main benefit, the main risk.>

- Services proposed: <n>
- Devices to onboard: <n>
- New ACL grants/SSH rules: <n>
- Tailground result: <pass/fail/NOT AVAILABLE>

## 2. App → destination map

| App | Current exposure | Proposal | Proposed name | Ports | Candidate hosts | Clients | Why | Migration impact |
|---|---|---|---|---|---|---|---|---|
| <app> | <host:port / none / observed> | <Service / keep serve> | svc:<name> | tcp:<port> | <tagged nodes> | <src aliases> | <reason> | <what clients change> |

<For each row that keeps host:port navigation, say why a Service is not worth it.>

## 3. Service designs (paper only)

### svc:<name>

- Ports: `tcp:<port>` (TCP only for L4/L7)
- Tags: `tag:<name>`
- Host candidates: <nodes>, each with v1.86+ and a tag-based identity
- Approval path: autoApprovers.services / manual admin approval — <which>
- `addrs`: omit on create; on update send both IPv4 and IPv6 from GET
- TailVIP: **PLACEHOLDER** <no invented real IP>
- Drain/migration plan: <how to move an existing serve port>

## 4. Device onboarding plan

| Device | Role | Join method | Tags | SSH rules / calling identities | Port grants | Verify | Caveats |
|---|---|---|---|---|---|---|---|
| <name> | <role> | native `tailscale up --hostname=<name>` (describe, do not run) | tag:<x> | <one rule per identity> | <src → dst:port> | <inside-box checks> | <restricted ACL, etc.> |

## 5. Draft ACL (complete policy, not applied)

```json
{
  "tagOwners": { "tag:<name>": ["<owner>"] },
  "grants": [
    { "src": ["<src>"], "dst": ["svc:<name>"], "ip": ["tcp:<port>"] }
  ],
  "ssh": [
    { "action": "accept", "src": ["<identity>"], "dst": ["tag:<name>"], "users": ["<user>"] }
  ],
  "autoApprovers": { "services": { "svc:<name>": ["tag:<name>"] } },
  "tests": [
    { "src": "<src>", "accept": ["<mock-vip>:<port>"], "deny": ["<mock-vip>:22"] }
  ]
}
```

Base: <live policy from GET /acl, or "built from scratch — not live-verified">.
Full draft file: <path to policy.hujson / snapshot.json>.

## 6. Tailground verification

- MCP available: <yes / no (reason)>
- `validate_policy`: <pass/fail; errors, warnings, probe gaps>
- `run_policy_tests`: <passed n/n>
- `check_access`: <src → dst:proto/port = allow|deny>
- Not modeled by Tailground: `autoApprovers.services`, app connectors, live posture
- Live API `/acl/validate` / `/acl/preview` (non-mutating): <done / not done>

## 7. Diff vs live policy

- Added: <grants / SSH rules / tags / approvers>
- Removed or replaced: <rules, including legacy acls converted to grants>
- Risk of each: <one line each>
- Live policy unreadable? <yes — state what could not be checked>

## 8. Open questions for Sam

1. <decision needed>
2. <decision needed>

## 9. Proposed execution order (requires separate approval)

1. <step, with the skill that would perform it>
2. <step>

---

**Attestation:** NO CHANGES MADE. No `tailscale up/set/serve`, no API writes,
no policy pushes. Only local report/draft files were written. Tailground
results describe a mock snapshot, not the live tailnet.
