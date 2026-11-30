#!/usr/bin/env bash
# patch_report.sh - Summarize patch status for this RHEL host.
# Outputs a short text report: OS, kernel, uptime, pending updates by severity,
# whether a reboot is needed, and last dnf transaction.
#
# Usage: ./patch_report.sh [-o output_file]
set -euo pipefail

OUT=""
while getopts "o:h" opt; do
  case "$opt" in
    o) OUT="$OPTARG" ;;
    h) echo "Usage: $0 [-o output_file]"; exit 0 ;;
    *) exit 1 ;;
  esac
done

report() {
  echo "=== Patch Report: $(hostname -f) ==="
  echo "Generated : $(date -Is)"
  echo "OS        : $(. /etc/os-release && echo "$PRETTY_NAME")"
  echo "Kernel    : $(uname -r)"
  echo "Uptime    : $(uptime -p)"
  echo

  echo "--- Pending updates by severity ---"
  for sev in Critical Important Moderate Low; do
    count=$(dnf -q updateinfo list --sec-severity="$sev" 2>/dev/null | grep -c . || true)
    printf '%-10s %s\n' "$sev" "$count"
  done
  echo

  echo "--- Pending security advisories ---"
  dnf -q updateinfo list security 2>/dev/null | head -25 || true
  echo

  echo "--- Reboot required? ---"
  if needs-restarting -r >/dev/null 2>&1; then
    echo "No"
  else
    echo "YES - kernel or core libraries updated"
  fi
  echo

  echo "--- Last dnf transaction ---"
  dnf history list 2>/dev/null | sed -n '1,4p' || true
}

if [[ -n "$OUT" ]]; then
  report | tee "$OUT"
else
  report
fi
