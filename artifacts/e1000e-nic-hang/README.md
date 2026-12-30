# e1000e NIC hang — monitor & hardening artifacts

Reusable assets for the incident documented in
`docs/homelab/platform/e1000e-nic-hang.md` (Intel PCH gigabit "Detected Hardware
Unit Hang" on mini-PC/NUC-class homelab hosts).

| File | Purpose |
|---|---|
| `monitor-e1000e-hang.sh` | Systemd-timer-friendly watchdog: counts new hang events in the current boot's kernel journal, appends to a log, fires an optional alert command. |
| `harden-e1000e.sh` | Adds `pcie_aspm=off` to the kernel cmdline and regenerates the bootloader config (idempotent, backs up `/etc/default/grub`). |

## Install (host)

```bash
sudo install -m 0755 monitor-e1000e-hang.sh /usr/local/sbin/
sudo /usr/local/sbin/monitor-e1000e-hang.sh --install   # enables 5-min systemd timer
sudo /usr/local/sbin/monitor-e1000e-hang.sh --status    # baseline check
sudo install -m 0755 harden-e1000e.sh /usr/local/sbin/
sudo /usr/local/sbin/harden-e1000e.sh --apply           # add pcie_aspm=off (needs reboot)
```

Optional alerting, three ways:
1. `E1000E_ALERT_CMD` on the host (fires whenever the monitor logs new hangs).
2. A **script-only Hermes cron** (no LLM tokens): `artifacts/e1000e-nic-hang/nic-hang-watch.sh` as a `--no-agent` cron job — empty output = silent, alert only on new events.
3. Tail `/var/log/e1000e-hang-monitor.log` from any other node.

## Verify

```bash
systemctl status e1000e-hang-monitor.timer
cat /var/log/e1000e-hang-monitor.log
# after reboot:
grep -o pcie_aspm /proc/cmdline
```

All paths are overridable via `E1000E_MONITOR_*` / `E1000E_ALERT_CMD` environment
variables — see the header of `monitor-e1000e-hang.sh`.
