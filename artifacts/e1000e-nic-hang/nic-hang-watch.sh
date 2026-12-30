#!/usr/bin/env bash
#
# nic-hang-watch.sh — no-LLM watchdog for the e1000e hang monitor.
#
# Designed to run as a SCRIPT-ONLY Hermes cron job (no_agent=true):
#   * stdout is delivered verbatim to the configured channel
#   * EMPTY stdout = silent tick (nothing is sent)
#   * non-zero exit or ssh failure = error alert
#   * no LLM tokens are spent on any tick - it is pure shell
#
# It greps the remote monitor log for "NEW:" lines (written by
# monitor-e1000e-hang.sh) and only prints when a new line has appeared since
# the last successful tick, remembering its place in a local state file.
#
# Install: copy to <HERMES_HOME>/scripts/ and create the cron job:
#   hermes cron create "0 */6 * * *" --no-agent --script nic-hang-watch.sh \
#     --deliver <channel> --name "NIC hang watch"
#
# Overrides for testing:
#   NIC_WATCH_HOST  remote host/alias              (default: <TARGET_HOST>)
#   NIC_HANG_LOG    remote log path                (default: /var/log/e1000e-hang-monitor.log)
set -u

HOST="${NIC_WATCH_HOST:-<TARGET_HOST>}"
LOG_PATH="${NIC_HANG_LOG:-/var/log/e1000e-hang-monitor.log}"
STATE="${HERMES_HOME:-$HOME/.hermes}/scripts/.nic-hang-watch.last"

out="$(ssh -o BatchMode=yes -o ConnectTimeout=15 "root@${HOST}" \
    "grep 'NEW:' \"${LOG_PATH}\" 2>/dev/null | tail -8" 2>&1)" || {
    echo "ERROR: NIC hang watch cannot reach ${HOST} (ssh failed)."
    exit 1
}

# Nothing logged yet, or host reachable but log untouched -> stay silent.
if [ -z "${out}" ]; then
    exit 0
fi

last_line="$(printf '%s\n' "${out}" | tail -1)"

# Already alerted about the most recent event -> stay silent.
if [ -f "${STATE}" ] && [ "$(cat "${STATE}" 2>/dev/null)" = "${last_line}" ]; then
    exit 0
fi

# New events: deliver them and remember where we left off.
printf '⚠ e1000e hang monitor detected new NIC hang event(s):\n%s\n\nAction: check %s on %s; the pcie_aspm=off reboot is still pending.\n' \
    "${out}" "${LOG_PATH}" "${HOST}"
printf '%s\n' "${last_line}" > "${STATE}"
exit 0
