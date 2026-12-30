#!/usr/bin/env bash
#
# harden-e1000e.sh
#
# Reduce recurrence of the Intel e1000e "Detected Hardware Unit Hang" on
# mini-PC / NUC homelab hosts by disabling PCIe ASPM on the kernel cmdline and
# regenerating the bootloader config. Idempotent, with a backup of
# /etc/default/grub before any edit. A reboot is required for the cmdline to
# take effect; the script surfaces that explicitly.
#
# Usage:
#   harden-e1000e.sh --status   report current cmdline + NIC driver state
#   harden-e1000e.sh --apply    add pcie_aspm=off to GRUB cmdline, regenerate config
#   harden-e1000e.sh --rollback restore the pre-apply backup of /etc/default/grub
#
# Works on Fedora/RHEL (grub2-mkconfig) and Debian/Ubuntu (update-grub).
set -euo pipefail

GRUB_DEF="/etc/default/grub"
OPT="pcie_aspm=off"
BACKUP="${GRUB_DEF}.e1000e-harden.bak"

require_root() {
    [ "$(id -u)" -eq 0 ] || { echo "error: run as root" >&2; exit 2; }
}

regenerate_grub() {
    if command -v grub2-mkconfig >/dev/null 2>&1; then
        grub2-mkconfig -o /boot/grub2/grub.cfg
    elif command -v update-grub >/dev/null 2>&1; then
        update-grub
    else
        echo "error: no grub2-mkconfig/update-grub found" >&2
        return 2
    fi
}

do_status() {
    echo "grub_def:  ${GRUB_DEF}"
    grep -n "GRUB_CMDLINE_LINUX" "${GRUB_DEF}" 2>/dev/null | head -3 || true
    echo "running:   $(cat /proc/cmdline)"
    echo "aspm_now:   $(grep -o pcie_aspm /proc/cmdline || echo 'off (awaiting reboot)')"
    echo "eth_devs:"
    lspci -nnk 2>/dev/null | grep -iA3 -E 'ethernet' | grep -iE 'ethernet controller|driver in use|kernel modules' | head -6 || echo "  (lspci unavailable)"
}

do_apply() {
    require_root
    [ -f "${GRUB_DEF}" ] || { echo "error: ${GRUB_DEF} missing" >&2; exit 2; }
    if grep -q "${OPT}" "${GRUB_DEF}"; then
        echo "already present: ${OPT} in ${GRUB_DEF}"
    else
        if [ ! -f "${BACKUP}" ]; then
            cp -a "${GRUB_DEF}" "${BACKUP}"
            echo "backup:    ${BACKUP}"
        fi
        # Append to the current GRUB_CMDLINE_LINUX value (double-quoted), creating one if absent.
        if grep -q '^GRUB_CMDLINE_LINUX=' "${GRUB_DEF}"; then
            cur="$(grep -E '^GRUB_CMDLINE_LINUX=' "${GRUB_DEF}" | tail -1 \
                   | sed -E 's/^GRUB_CMDLINE_LINUX=//; s/^"//; s/"$//')"
            newval="${cur} ${OPT}"
            newval="${newval## }"
            sed -i "s|^GRUB_CMDLINE_LINUX=.*|GRUB_CMDLINE_LINUX=\"${newval}\"|" "${GRUB_DEF}"
        else
            printf 'GRUB_CMDLINE_LINUX="%s"\n' "${OPT}" >>"${GRUB_DEF}"
        fi
        echo "updated:   ${GRUB_DEF}"
    fi
    regenerate_grub
    echo
    echo "REBOOT REQUIRED for pcie_aspm=off to take effect."
    echo "Verify after reboot:  grep -o pcie_aspm /proc/cmdline"
}

do_rollback() {
    require_root
    [ -f "${BACKUP}" ] || { echo "no backup at ${BACKUP}" >&2; exit 2; }
    cp -a "${BACKUP}" "${GRUB_DEF}"
    regenerate_grub
    echo "restored ${BACKUP} -> ${GRUB_DEF}; reboot required to apply"
}

case "${1:-}" in
    --status)   do_status ;;
    --apply)    do_apply ;;
    --rollback) do_rollback ;;
    *) echo "usage: $0 {--status|--apply|--rollback}" >&2; exit 2 ;;
esac
