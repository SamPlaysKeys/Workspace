---
type: README-Note
---
# Artifacts

Reusable code, scripts, and configurations that can be applied across projects.

> **Note:** Reference artifacts from previous work will be added here once they've been reviewed and cleaned of any potential secrets or sensitive information.

## Structure

```
artifacts/
├── ansible/              # Ansible playbooks, roles, inventory templates, and AAP exporter tools
│   ├── aap-agents/                    # AAP CLI tools & Agent Skills (stream, scan, triage, gate, PR evidence)
│   └── aap-template-export/           # Production & minimal Bash scripts + Python PoC to export AAP templates
├── articulate-storyline/ # Web Objects for Articulate Storyline courses
├── bash/                 # Shell scripts and utilities
├── code-review/          # Smooth Brain Review skill (context-free subagent congress) + ADRs
├── git-workflows/        # Agent Skills for PR lifecycle (Copilot triage, PR drift synchronization)
├── homelab-doc-kit/      # Portable, dependency-free kit to scaffold homelab docs with an AI assistant
├── jamboard/             # Google Jamboard (baracus) RAPT HID probe, uinput pen/eraser daemon, scaler CLI & systemd units
├── openshift/            # OpenShift automation (YAML, Ansible, scripts, AI execution plans)
│   ├── bigfix-agent-deployment/       # BigFix Host Agent privileged DaemonSet (Helm / GitOps)
│   ├── bigfix-discovery-deployment/   # BigFix Inventory & Node Feature Discovery Operator (Helm / GitOps)
│   ├── openshift-upgrades/            # AI upgrade plan.md blueprints and upgrade execution artifacts
│   ├── openshift-virtualization-upgrade/ # OCP Virtualization upgrade playbooks and ACM policies
│   └── readiness-validation-ansible/  # Multi-play cluster readiness pattern + examples
├── security/             # Security & sanitization skills (interactive secret & infra redaction)
└── tailscale-skills/     # Hermes skills: joins, Services/ACL drafting, read-only what-if plans
```

## Usage

Artifacts here are designed to be:
- **Portable** — Can be copied or referenced from other repositories
- **Documented** — Each artifact should explain its purpose and usage
- **Tested** — Where applicable, include validation or test cases

## Contributing Artifacts

When creating reusable artifacts:
1. Place in the appropriate subdirectory
2. Include a header comment explaining purpose and usage
3. Document any dependencies or prerequisites
