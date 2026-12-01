# Runbook: Disk full (`/var`)

**Inject:** `make incident SCENARIO=disk_full TARGET=app01`
**Suggested priority:** P2 (service degradation likely, logging and package updates failing)

## Symptoms
- Services fail to write logs or temp files; `dnf` errors about disk space
- `df -h` shows `/var` (or `/`) at 100%

## Triage
1. Confirm scope: `ansible all -a "df -h /var"` (from control)
2. On the host, find the filesystem: `df -hT` and inodes: `df -i`
3. Find what is using it:
   ```bash
   sudo du -xh /var --max-depth=1 | sort -h | tail
   sudo find /var -xdev -type f -size +100M -exec ls -lh {} \;
   ```
4. Check whether a process still holds a deleted file open: `sudo lsof +L1`
5. Check logs for the start time: `sudo journalctl --since "1 hour ago" -p err`

## Likely cause
A very large file (here `/var/incident-fill.img`) filled the volume.

## Fix
- Remove or move the file after confirming it is safe: `sudo rm /var/incident-fill.img`
- For logs: `sudo journalctl --vacuum-size=200M`, and check `logrotate` is working
- For `dnf` cache: `sudo dnf clean all`

## Verify
`df -h /var` shows free space, services write logs again, `sudo dnf check-update` runs.

## Prevent
- Alert at 80% and 90% disk usage
- Separate `/var/log` volume with its own quota
- Review log rotation and retention
