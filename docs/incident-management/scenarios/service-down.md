# Runbook: Service down (chronyd will not start)

**Inject:** `make incident SCENARIO=service_down TARGET=app01`
**Suggested priority:** P3 (time sync loss; higher if Kerberos/AD is in use)

## Symptoms
- `systemctl status chronyd` shows `failed`
- `make patch` stops after wave 1 with "Canary host unhealthy after patching" (try it!)

## Triage
1. `systemctl status chronyd -l`
2. `sudo journalctl -u chronyd -n 50 --no-pager` and read the error text
3. Validate the config you suspect: look at `/etc/chrony.conf` and the lines the log points at
4. Check what changed: `ls -l --time-style=full-iso /etc/chrony.conf*`, and `rpm -V chrony`
5. Check the damage: `timedatectl`, `chronyc tracking` (will fail while the service is down)

## Likely cause
Invalid directive in `/etc/chrony.conf`.

## Fix
- Correct the config line (or restore the packaged default), then `sudo systemctl restart chronyd`
- `sudo systemctl enable chronyd`

## Verify
`systemctl is-active chronyd` returns `active`, `chronyc tracking` shows a reference source, `chronyc sources -v` lists servers.

## Prevent
- Config management (the `baseline` role) owns this file; rerun it to restore known-good state
- Validate changes before restart, and alert on failed units (`systemctl --failed`)
