---
type: Troubleshooting
status: Active
system: Homelab virtualization host (Intel N-series mini-PC / NUC class)
related_to: [Tailscale, KVM/libvirt, NetworkManager]
references:
  - https://wiki.archlinux.org/title/Network_configuration/Ethernet - e1000e Intel NIC troubleshooting
---

# Intel e1000e NIC "Hardware Unit Hang" on a mini-PC Homelab Host

## Summary

A homelab virtualization host (mini-PC class, PCH-integrated Intel 1 GbE NIC, `e1000e` driver)
dropped off the tailnet for over an hour. From the outside it looked like a node outage;
from the console the OS was fully up the whole time. The NIC had wedged at the hardware
level, the kernel driver's watchdog was reporting a hang every ~2 seconds, and only a
power cycle recovered it.

This playbook documents the incident, how to recognize the same class of failure, and the
prevention + monitoring you can deploy on any mini-PC/NUC-family host.

## Symptoms

- Node shows **offline / unreachable** in the Tailscale admin console or peer netmaps,
  even though the machine is on and console-responsive.
- On the host, `dmesg`/journal repeatedly print (about every 2 seconds):

  ```
  e1000e 0000:00:1f.6 <IFACE>: Detected Hardware Unit Hang:
                  TDH  <7a>
                  TDT  <8a>
                  next_to_use <8a>
                  next_to_clean <79>
  ```

- Outbound connectivity collapses at the same moment: `no route to host`,
  `network is unreachable` (IPv6 paths), Tailscale DERPs unreachable, DNS bootstrap
  failures, captive-portal detection loops in `tailscaled` logs.
- The host's own services (VMs, SSH on the local interface) keep running; only the
  wedged NIC's path is dead.

## Root Cause

The PCH-integrated Intel gigabit controller (`e1000e`, e.g. I219/I225-class devices found
on N100/N-series mini-PCs and NUCs) entered a hardware unit hang: the TX/RX descriptor
ring stopped advancing (`TDH` frozen), the driver watchdog fired, and repeated resets
could not recover the device. The driver cannot unfreeze the controller in software;
the ring stays stuck until the controller is reset by a full **power cycle**.

Contributing factors commonly seen on this hardware class:

- **PCIe ASPM / low-power link states** interacting badly with the NIC (the most common
  trigger; disabling ASPM is the standard first mitigation).
- A marginal cable, port, or unmanaged switch on the wired link.
- A driver/firmware mismatch; a kernel update with a fixed driver substantially reduces
  recurrence.

The OS never crashed: systemd, VMs, Docker and `libvirt-guests` all shut down cleanly
when the operator pressed the power button (ACPI power-key short press = graceful
poweroff). The hang itself is not a reboot-worthy kernel panic.

## Diagnosis

Run these on the host to confirm the pattern:

```bash
# How many hang events in the last boot?
journalctl -k -b --no-pager | grep -c "Detected Hardware Unit Hang"

# When did they start and how dense?
journalctl -k -b --no-pager | grep "Detected Hardware Unit Hang" | head -3
journalctl -k -b --no-pager | grep "Detected Hardware Unit Hang" | tail -3

# Was there any scheduled job at the onset? (expect: none)
journalctl -b --since "<onset minus 5 min>" --until "<onset plus 2 min>" \
  | grep -iE "Starting|Started|timer" | tail

# NIC identity and driver
lspci -nnk | grep -A3 -i ethernet
ethtool -i <IFACE>

# Reboot/power history (clean shutdown via ACPI power key looks like this)
last -x | head
journalctl --list-boots | head
```

Onset with no timer/cron activity, plus the 2-second watchdog cadence, distinguishes a
hardware/ASPM hang from a software/load-triggered event.

## Resolution

Immediate: **power cycle** the host (physical power button or IPMI/PDU). The ACPI
power-key path gives a clean shutdown; guests on `libvirt` are suspended by
`libvirt-guests.sh` and resume after boot.

Preventive hardening (scripted in `artifacts/e1000e-nic-hang/harden-e1000e.sh`):

1. Add `pcie_aspm=off` to the kernel cmdline (`GRUB_CMDLINE_LINUX` in `/etc/default/grub`)
   and regenerate the bootloader config (`grub2-mkconfig -o /boot/grub2/grub.cfg`
   on Fedora/RHEL, `update-grub` on Debian/Ubuntu).
2. Reboot once to apply — verify with `grep -o pcie_aspm /proc/cmdline`.
3. Update kernel + NIC firmware opportunistically; re-test cable/port if it recurs at
   the same site.

Monitoring (scripted in `artifacts/e1000e-nic-hang/monitor-e1000e-hang.sh`):

- A systemd timer runs the monitor every 5 minutes; it watches the current boot's
  journal for new hang events and appends timestamped entries to
  `/var/log/e1000e-hang-monitor.log`.
- An optional `ALERT_CMD` hook fires when new hangs are found, so you can wire in a
  Tailscale Serve webhook, a chat notification, or any other alert path.
- Because the log is plain text, an off-host check (e.g. a cron job on another node)
  can tail it and page you when the count grows without waiting for the tailnet to
  go dark again.

## Verification

```bash
systemctl status e1000e-hang-monitor.timer          # timer active
cat /var/log/e1000e-hang-monitor.log               # "0 new / N total" baseline
grep -o pcie_aspm /proc/cmdline                     # hardening active (after reboot)
ethstat=$(ethtool -S <IFACE> | grep -ciE 'errors|drops'); echo $ethstat  # expect 0
```

## Notes for this host class

- This exact failure has been reported across N-series and NUC-family hardware with the
  PCH gigabit controller; treat any repeated `Detected Hardware Unit Hang` as a
  power-management/hardware issue first, not a Tailscale or VM problem.
- A "node offline" report from a tailnet client does not mean the box rebooted or
  crashed — check the host console/`journalctl --list-boots` before assuming a crash.
- The 3,471 hang events in the affected boot spanned about 90 minutes until the manual
  power cycle. The clean ACPI shutdown meant zero filesystem/VM damage.
