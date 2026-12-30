#!/usr/bin/env bash
#
# monitor-e1000e-hang.sh
#
# Watch the current boot's kernel journal for new Intel e1000e
# "Detected Hardware Unit Hang" events and log them. Designed to run from a
# systemd timer (default every 5 minutes) on mini-PC/NUC homelab hosts whose
# PCH gigabit NIC is prone to the watchdog hang (see
# docs/homelab/platform/e1000e-nic-hang.md).
#
# Detection strategy: count hang lines in the *current boot* (journald boot id).
# Each run stores (boot_id, count) in a small state file; when the count for the
# current boot exceeds the stored count, the new events are appended to the log
# (with an optional ALERT_CMD hook). A fresh boot resets the baseline so a
# reboot itself is not treated as an event.
#
# Usage:
#   monitor-e1000e-hang.sh --install   install the unit files + enable the timer
#   monitor-e1000e-hang.sh --run       scan once and log/alert on new events (timer action)
#   monitor-e1000e-hang.sh --status    print state + latest log tail
#   monitor-e1000e-hang.sh --uninstall remove unit files and disable the timer (state kept)
#
# Environment overrides (all optional):
#   E1000E_MONITOR_IFACE   interface to mention in log lines               (default: eno2)
#   E1000E_MONITOR_STATE   state dir                                       (default: /var/lib/e1000e-hang-monitor)
#   E1000E_MONITOR_LOG     log file                                        (default: /var/log/e1000e-hang-monitor.log)
#   E1000E_ALERT_CMD       command run (string) when new hangs are logged  (default: none)
#
# Exit codes: 0 = ok, 2 = error. New hangs found is still exit 0 so systemd
# timers don't flap; rely on the log/alert side-effect instead.
set -euo pipefail

IFACE="${E1000E_MONITOR_IFACE:-eno2}"
STATE_DIR="${E1000E_MONITOR_STATE:-/var/lib/e1000e-hang-monitor}"
LOG_FILE="${E1000E_MONITOR_LOG:-/var/log/e1000e-hang-monitor.log}"
ALERT_CMD="${E1000E_ALERT_CMD:-}"
PATTERN="Detected Hardware Unit Hang"
STATE_FILE="${STATE_DIR}/state"
LOCK_FILE="${STATE_DIR}/lock"
UNIT_DIR="/etc/systemd/system"

log() { printf '%s %s: %s\n' "$(date '+%F %T %Z')" "$(hostname -s 2>/dev/null || echo host)" "$*" >>"$LOG_FILE"; }

current_boot_id() {
    # /proc boot id is stable for the running boot and needs no journal parsing.
    cat /proc/sys/kernel/random/boot_id 2>/dev/null || echo unknown
}

current_hang_count() {
    # grep -c returns 1 (and prints 0) when no matches; handle both.
    journalctl -k -b --no-pager 2>/dev/null | grep -c "${PATTERN}" || true
}

require_root() {
    [ "$(id -u)" -eq 0 ] || { echo "error: run as root" >&2; exit 2; }
}

do_install() {
    require_root
    mkdir -p "${STATE_DIR}"
    if [ ! -e "${STATE_FILE}" ]; then
        echo "$(current_boot_id) $(current_hang_count)" >"${STATE_FILE}"
        log "monitor initialised (baseline $(current_hang_count) hangs this boot)"
    fi
    # shellcheck disable=SC2016
    cat >"${UNIT_DIR}/e1000e-hang-monitor.service" <<'EOF'
[Unit]
Description=e1000e hardware hang monitor

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/monitor-e1000e-hang.sh --run
EOF
    # shellcheck disable=SC2016
    cat >"${UNIT_DIR}/e1000e-hang-monitor.timer" <<'EOF'
[Unit]
Description=Run e1000e hang monitor every 5 minutes

[Timer]
OnBootSec=2min
OnUnitActiveSec=5min
AccuracySec=30s

[Install]
WantedBy=timers.target
EOF
    systemctl daemon-reload
    systemctl enable --now e1000e-hang-monitor.timer >/dev/null
    echo "installed: ${UNIT_DIR}/e1000e-hang-monitor.timer (active)"
}

do_uninstall() {
    require_root
    systemctl disable --now e1000e-hang-monitor.timer >/dev/null 2>&1 || true
    rm -f "${UNIT_DIR}/e1000e-hang-monitor.service" "${UNIT_DIR}/e1000e-hang-monitor.timer"
    systemctl daemon-reload
    echo "removed timer units (state kept in ${STATE_DIR})"
}

do_run() {
    mkdir -p "${STATE_DIR}"
    ( flock -n 9 || { echo "another run in progress" >&2; exit 0; }
      boot="$(current_boot_id)"
      cnt="$(current_hang_count)"
      prev_boot=""; prev_cnt=0
      if [ -f "${STATE_FILE}" ]; then
          read -r prev_boot prev_cnt <"${STATE_FILE}" || true
      fi
      if [ "${boot}" != "${prev_boot}" ]; then
          # Fresh boot: reset baseline, no alert (the reboot was already known).
          printf '%s %s\n' "${boot}" "${cnt}" >"${STATE_FILE}"
          return 0
      fi
      if [ "${cnt}" -gt "${prev_cnt:-0}" ]; then
          new=$((cnt - prev_cnt))
          log "NEW: ${new} hang event(s) detected (total ${cnt} this boot, iface ${IFACE})"
          if [ -n "${ALERT_CMD}" ]; then
              eval "${ALERT_CMD}"
          fi
      fi
      printf '%s %s\n' "${boot}" "${cnt}" >"${STATE_FILE}"
    ) 9>"${LOCK_FILE}"
}

do_status() {
    mkdir -p "${STATE_DIR}"
    echo "state_dir: ${STATE_DIR}"
    echo "log_file:  ${LOG_FILE}"
    echo "current:   $(current_hang_count) hangs this boot (boot $(current_boot_id))"
    if [ -f "${STATE_FILE}" ]; then
        echo "stored:    $(cat "${STATE_FILE}")"
    else
        echo "stored:    (none yet)"
    fi
    echo "timer:     $(systemctl is-active e1000e-hang-monitor.timer 2>/dev/null || echo unknown)"
    echo "--- latest log ---"
    tail -5 "${LOG_FILE}" 2>/dev/null || echo "(log empty)"
}

case "${1:-}" in
    --install)   do_install ;;
    --uninstall) do_uninstall ;;
    --run)       require_root; do_run ;;
    --status)    require_root; do_status ;;
    *) echo "usage: $0 {--install|--uninstall|--run|--status}" >&2; exit 2 ;;
esac
