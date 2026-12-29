---
name: tailscale-it
description: "Use when joining Tailscale nodes or serving ports/Services."
version: 0.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tailscale, homelab, acl, services, tailground]
---

# Tailscale It

> **STATUS: DRAFT (0.1.0).** Written as a guide for a homelab-connected Hermes
> bot. Sections 1-6 are operational procedure; section 7 is a worked example
> that was actually compiled and test-passed through the Tailground MCP. Treat
> any IP, tag, or `svc:` name in it as a placeholder until you check it against
> the live tailnet.

## When to use

- Sam asks to put a new machine/VM on the tailnet, or fix a node that cannot
  be reached.
- An app needs to be reachable over the tailnet and the choice is between a
  plain `tailscale serve` port and a named Tailscale Service.
- A Service needs to be defined/approved through the Tailscale API.
- Grants/ACLs/SSH rules are being written and must be checked before they go
  anywhere near the live policy.
- Sam wants a "what if" / dry-run write-up first — use the read-only
  `tailscale-whatif` sub-skill; it maps apps to Services, plans onboarding, and
  drafts the ACL without changing anything.

Never change the live tailnet policy or create/delete a Service on a verbal
nod alone: draft locally, verify, show the diff, get explicit approval.

## 1. Host:port navigation vs a Tailscale Service

"Port navigation" here means a client going to a **host's** address and port:
`https://<node>.<tailnet>.ts.net:<port>` from `tailscale serve --https=<port>`,
or `http://100.x.y.z:<port>` directly. It ties the URL to one node and one
port; ACLs must grant the host's tag on that port; moving the app or adding a
second instance changes the address clients use.

A **Tailscale Service** (`svc:<name>`) publishes a stable MagicDNS name plus a
virtual IP (TailVIP) that fronts one or more tagged host devices. Clients use
the service name; ACLs target `svc:<name>`; backends can be drained, replaced,
or added without touching clients.

| Situation | Use |
|---|---|
| One throwaway dev port on one box, nobody else depends on the URL | plain `tailscale serve --https=<port>` (host:port navigation) |
| Shared/persistent internal app, MCP server, DB, webhook receiver | Service |
| More than one backend, failover, regional hosts, migrations | Service |
| Want one stable URL and one ACL rule independent of hostnames | Service |
| Need UDP, or exact packet boundaries, and the host is Linux | Service L3 `--tun` endpoint (Linux only, extra OS config) |
| Public internet exposure | `tailscale funnel`, not a Service; Services are tailnet-scoped |

Service constraints worth saying out loud: hosts need Tailscale **v1.86+** and
a **tag-based identity** (a user-authenticated device cannot host one); only
TCP is supported for L4/L7 endpoints; TailVIPs accept inbound connections only;
Linux clients older than v1.94 need `sudo tailscale set --accept-routes` to pick
up Service routes.

Funnel/serve on a single node still needs the operator grant and the port
rules below — a Service does not skip ACLs, it just gives them a stable dst.

## 2. Connect a machine to the tailnet

Per Sam's standing rule: **native device-login flow only**. Never use the
Aperture `Tailnet_provision_node` tool — its OAuth client is dead and returns
"Unknown OAuth App".

```bash
# On the new box (Debian: use the install script; distro repos are stale)
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --hostname=<name>      # prints https://login.tailscale.com/a/<code>
```

Relay the auth URL to Sam; it works in any browser. Detach the `up` call
(`nohup`/`setsid`) or it blocks the shell. Verify from a peer with
`tailscale status | grep <name>` — but see the restricted-ACL exception below.

If the box is on a restricted tailnet ACL, other peers will not see it at all:
no netmap entry, ping says "no matching peer", MagicDNS lookup fails. That is
the ACL working, not a failed join. Verify **from inside** the box:
`tailscale status` (Self online with a tailnet IP) and `tailscale whoami`.

Tailscale SSH, when needed (order matters):
1. Reach the box over the local LAN first with its per-VM key —
   `ssh -i <key> <user>@<NAT-IP>`; tailnet SSH is not usable until enabled.
2. In the guest: `sudo tailscale set --ssh`; confirm with
   `tailscale debug prefs | grep RunSSH` → `"RunSSH": true`.
3. Add a separate SSH rule for **each calling identity**. On Sam's lab the
   control box (his user login) and the Aperture MCP node are different
   identities; one `ssh` rule does not cover both. The MCP tools execute as
   the `ai` node (also tagged `tag:aperture`), not as the stale
   `aperture-340153` macOS peer.
4. Add a **port grant** to the destination too, or the SSH rule alone still
   drops the data lane (e.g. `tag:ai` → `tag:meadowblue` all ports).
5. Test control-box SSH first, then MCP `run_command` with an explicit
   `user:` (root-vs-login errors mean policy is fine and only the login is
   wrong). A missing ACL path is a silent timeout; a wrong user is an explicit
   "Tailscale SSH refused ... as user root".

MagicDNS follows ACL reach: a name that does not resolve for a caller is
usually a missing grant, not broken DNS. Add the rule before debugging DNS.

## 3. Define and approve a Service through the API

Authentication: use an API access token from the admin console as
`Authorization: Bearer $TAILSCALE_API_TOKEN`, or an OAuth client token. Keep
secrets in `.env`/the vault, never in a skill, a command line, or chat. Use
`-` as `<tailnet>` for the key's own tailnet.

OAuth scopes (least privilege):
- `services` to create/update/delete Services; add `devices:core` for the
  host-approval endpoints.
- `services:read` for read-only listing.
- `policy_file` (+ `devices:core`, `devices:posture_attributes`) to change the
  policy; `policy_file:read` to read/validate/preview it.

Endpoints (all under `https://api.tailscale.com/api/v2`):

```bash
TS=https://api.tailscale.com/api/v2/tailnet/-/services
AUTH="Authorization: Bearer $TAILSCALE_API_TOKEN"

curl -sS -H "$AUTH" $TS                                   # list
curl -sS -H "$AUTH" $TS/svc:mcp                           # get (addrs, ports, tags)

# Create: PUT is create-or-UPDATE and REPLACES the Service config.
curl -sS -X PUT -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"name":"svc:mcp","displayName":"MCP","ports":["tcp:443"],"comment":"MCP server for agents","tags":["tag:mcp"]}' \
  $TS/svc:mcp

curl -sS -H "$AUTH" $TS/svc:mcp/devices                    # list hosts + approval
curl -sS -X POST -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"approved":true}' $TS/svc:mcp/device/<nodeId>/approved
```

Create/update pitfalls:
- `ports` entries are `tcp:<port>`; TCP is the only supported transport.
  `do-not-validate` skips endpoint validation.
- On **create**, omit `addrs` or supply one IPv4. On **update**, GET first and
  send **both** addresses (IPv4 then IPv6) or the API returns 400 "addrs must
  contain 2 elements"; only the IPv4 may change. A PUT with a different `name`
  renames the Service.
- Deleting a Service releases its TailVIPs and breaks every client using the
  name — get Sam's explicit say-so.

On the host(s), advertise the endpoint (CLI does config + advertisement in one
step, and implies background mode):

```bash
tailscale serve --service=svc:mcp --https=443 127.0.0.1:8080
tailscale serve status --json
tailscale status --json | jq '.Self.CapMap."service-host"'
```

Approve the pending host in the admin console, or pre-approve via policy:
`"autoApprovers": { "services": { "svc:mcp": ["tag:mcp"] } }`.
Drain before changing or removing a host config:
`tailscale serve drain svc:mcp`; then `off`, `clear`, or `reset`.

## 4. Write the whole grant/ACL set into a local draft

Never paste policy straight into the live API. Each run produces a draft set
under `~/.hermes/tailscale/` (or a path Sam names):

- `policy.hujson` — the complete policy: groups, hosts, tagOwners, grants,
  acls (only if converting legacy rules), ssh, sshTests, autoApprovers, tests.
- `snapshot.json` — mock tailnet used for verification (users + devices are
  required arrays; add `services` for any `svc:` test).
- `review.md` — what changed, why, verification results, and the diff.

Draft checklist — enumerate every lane, don't just add the new rule:
1. Node-join/MagicDNS visibility rules.
2. SSH rules, one per calling identity, plus a port grant to each dst.
3. Agent/API lane (e.g. Hermes VMs → the AI/aperture node on 443).
4. Service grants: `src` → `svc:<name>`, ports in `ip`.
5. Subnet routes / exit nodes via `autoApprovers` if any.
6. Deny-by-construction: no `*:*` catch-all; every `accept` has a `tests`
   counterpart, including a negative assertion.

Grammar reminder (it is easy to mix these up):
- **grants**: `src`/`dst` are plain aliases; ports live in `ip` as
  `"tcp:443"`, `"22"`, `"tcp:80,443"`, `"*"`.
- **acls** (older form): ports are suffixes on dst — `"tag:web:443"`.
  Convert legacy acls to grants rather than adding a parallel rule.
- `svc:<name>` is valid as a **grant dst** and rewrites to the Service VIP;
  it is not a source.
- ssh rules need `action` (`accept`/`check`), `src`, `dst`, and `users`.
- Every tag used by a device or Service must appear in `tagOwners`, or the
  compiler reports `tag not found` / an undeclared-tag warning.

## 5. Verify against Tailground (and say so if you cannot)

The Tailground MCP is available in this environment. Tool chain, in order:

1. `tailground_validate_policy` — syntax/compile errors, warnings, probe gaps.
2. `tailground_scaffold_snapshot` — starter mock tailnet from the policy;
   **edit it**, it cannot know the real nodes. Or write `snapshot.json` by
   hand from `tailscale status --json` / the API. Add a `services` entry
   (`name`, `vip`, `backends`) for every `svc:` destination you test.
3. `tailground_check_access` / `tailground_reachability_overview` — per-pair
   allow/deny and the rule that granted it. Use `dst: "svc:<name>"`.
4. `tailground_run_policy_tests` — runs the policy's own `tests`/`sshTests`.
5. `tailground_compare_policies` — before/after diff if this is an edit.
6. `tailground_share_link` — only with placeholder data, or after Sam
   explicitly agrees to share the real data. Never decide consent yourself.

What the verdict actually means: Headscale's policy compiler plus Tailscale's
packet filter over the **mock snapshot**, not a live tailnet. Consequences:
- `autoApprovers.services` is stripped — Tailground will not validate Service
  auto-approval. Check it manually or via the live admin console.
- `svc:<name>` is rewritten to the snapshot VIP; app-connector routing and
  live external posture integrations are not simulated.
- In Tailground `tests`, target the **VIP literal** (`100.96.0.10:443`), not
  `svc:name:443`; rewriting happens on grant dsts. Tailscale's live API accepts
  `svc:<name>:<port>` in tests, so sanity-check both surfaces.
- `probeGaps` (e.g. no icmp/udp probe over an `ip: ["*"]` grant) mean "not
  exercised", not "denied". Add probes or use `check_access` with that proto.
- Cross-tailnet `group://` / `tag://` syntax is Tailground's reading of an
  undocumented shape; treat it as approximate.

If the Tailground tools are missing, erroring, or the call cannot be made,
write that explicitly in `review.md`: "Tailground verification: NOT
AVAILABLE (reason)". Do not imply a green check that never happened. Fall
back to the live API: `GET /tailnet/-/acl` → edit →
`POST /tailnet/-/acl/validate` and `POST /tailnet/-/acl/preview` → a real
client-side `curl` against the name/port. Live validation is still not a
substitute for testing from an actual source device.

## 6. Apply, only after approval

- `POST /api/v2/tailnet/-/acl` **replaces the whole policy**; sections omitted
  from the JSON body are deleted and HuJSON comments are lost. Always send the
  complete object you got from `GET ... /acl` with `Accept: application/json`,
  edited, never a partial patch. If comments must survive, use the hujson
  content type with a `policy_file` URL/handle and check the live API docs for
  the exact body key first.
- A policy whose tests fail or that does not parse is rejected with 400 and
  nothing changes; a stale `If-Match` gives 412. Re-GET before retrying.
- Show the diff and the verification log to Sam; he pushes the change or
  explicitly tells you to.

Verification log template (fill at runtime, never leave blanks):
```
Tailground MCP available:        yes / no (reason)
validate_policy:                 pass / fail (errors, warnings, probe gaps)
run_policy_tests:                passed __/__
check_access verdicts:           src -> dst:proto/port = allow|deny
Live API validate/preview:       done / not done
Applied to live tailnet:         no (awaiting approval) / yes (who, when)
```

## 7. Worked example (compiled and test-passed through Tailground)

The [verified example](references/verified-example.json) holds the exact
policy, snapshot, probes, and result used here. Result: `validate_policy` → `valid: true`, 0 errors,
0 warnings; `run_policy_tests` → 5/5 passed; `tag:client → svc:mcp` on tcp/443
→ `allow`. Probe gaps were reported for icmp/udp/icmpv6 on the `ip: ["*"]`
grant — expected, not denials.

Shape of the verified policy (abbreviated; use the reference file verbatim):

```json
{
  "tagOwners": {
    "tag:hermes": ["owner@example.com"],
    "tag:meadowblue": ["owner@example.com"],
    "tag:ai": ["owner@example.com"],
    "tag:aperture": ["owner@example.com"],
    "tag:mcp": ["owner@example.com"],
    "tag:client": ["owner@example.com"]
  },
  "grants": [
    { "src": ["tag:hermes"], "dst": ["tag:ai"], "ip": ["tcp:443"] },
    { "src": ["tag:hermes"], "dst": ["tag:meadowblue"], "ip": ["*"] },
    { "src": ["owner@example.com"], "dst": ["tag:meadowblue"], "ip": ["tcp:22"] },
    { "src": ["tag:ai"], "dst": ["tag:meadowblue"], "ip": ["tcp:22"] },
    { "src": ["tag:client"], "dst": ["svc:mcp"], "ip": ["tcp:443"] }
  ],
  "ssh": [
    { "action": "accept", "src": ["owner@example.com"], "dst": ["tag:meadowblue"], "users": ["blue"] },
    { "action": "accept", "src": ["tag:ai"], "dst": ["tag:meadowblue"], "users": ["blue"] }
  ],
  "autoApprovers": { "services": { "svc:mcp": ["tag:mcp"] } },
  "tests": [
    { "src": "tag:hermes", "accept": ["tag:ai:443"], "deny": ["tag:ai:22"] },
    { "src": "tag:client", "accept": ["100.96.0.10:443"], "deny": ["100.96.0.10:22"] },
    { "src": "owner@example.com", "accept": ["tag:meadowblue:22"] }
  ]
}
```

The 100.96.0.10 VIP is illustrative; read the real one from
`GET /services/svc:mcp` before using it in a test.

## Pitfalls (seen in real verification runs)

- A tag on a device or Service that is missing from `tagOwners` fails the
  compile (`tag not found`), or produces a snapshot warning.
- A `tests` source with no grant to the service will fail against the VIP even
  though another source is granted — the test source is part of the assertion.
- `tag:<name>:<port>` in `tests` resolves to no IPs if no snapshot device
  actually carries that tag. Check the mock, not just the policy.
- MagicDNS failure is usually ACL reach, not DNS config.
- A tailnet SSH denial is a timeout when no path exists, but an explicit user
  refusal once the path exists — the error text tells you which layer failed.
- The Aperture MCP tools run as the `ai` node, not as a node whose name
  contains "aperture"; write rules against the live identity/tag.
