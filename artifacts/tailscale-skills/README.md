---
type: Note
_organized: true
---

# Tailscale Skills for Hermes

Portable copies of two Hermes skills for planning and performing Tailscale work
on a homelab tailnet. They are kept as plain skill directories so they can be
copied into any Hermes profile's skills folder without a build step.

## Contents

```
tailscale-skills/
├── README.md
└── skills/
    ├── tailscale-it/       # join machines, choose serve-port vs Service, API setup,
    │   │                   # draft/verify/apply grants and ACLs
    │   └── references/
    │       └── verified-example.json
    └── tailscale-whatif/   # read-only dry-run: app→Service map, onboarding plan,
                            # draft ACL, Tailground results, diff
        └── templates/
            └── what-if-report.md
```

## Install

Copy the two skill directories into a Hermes skills folder, for example:

```bash
cp -r skills/tailscale-it skills/tailscale-whatif ~/.hermes/skills/devops/
```

Then confirm with `skills_list(category='devops')`. The what-if skill is the
safe entry point: it only writes local report files and never touches a
tailnet. Use `tailscale-it` only after reviewing a plan and getting explicit
approval for the live changes.

## Verification status

The example policy in `tailscale-it/references/verified-example.json` was
actually run through the Tailground MCP: clean compile (0 errors, 0 warnings),
5/5 policy tests passed, and `tag:client → svc:mcp` on tcp/443 returned
`allow`. Probe gaps for icmp/udp/icmpv6 were reported and are expected.

Tailground evaluates a **mock snapshot**, not a live tailnet. It does not model
`autoApprovers.services`, app connectors, or live posture providers. Live API
validation and a real client-side check are still required before any apply.

## Public-repo sanitization

These copies are sanitized for a public repository: the owner's email is
`owner@example.com` and node addresses use documentation-style `100.64.0.x`
values. The IP at `100.96.0.10` is an illustrative Service VIP, not an assigned
address. No API tokens, OAuth client secrets, or credentials are included —
secrets are referenced by environment-variable name only. The skills were
removed from the installed Hermes skills folder; this artifact is now the
single source of truth. Copy one back into `~/.hermes/skills/devops/` only when
you want Hermes to auto-load it.

## Prerequisites

- Hosting a Tailscale Service requires Tailscale v1.86+ and a tagged host
  identity; Linux clients older than v1.94 need `--accept-routes` to pick up
  Service routes.
- Tailground MCP is optional but recommended; the skills record
  `NOT AVAILABLE` explicitly when it cannot be reached.
- Tailscale API access uses either an admin-console access token or an OAuth
  client with least-privilege scopes (`services`, `services:read`,
  `policy_file`, `policy_file:read`, plus the device scopes noted in the skill).
