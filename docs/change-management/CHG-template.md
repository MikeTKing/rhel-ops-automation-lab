# Change Request: CHG-YYYY-NNN

| Field | Value |
|---|---|
| Title | |
| Requester | |
| Change type | Standard / Normal / Emergency |
| Risk / Impact | Low / Medium / High |
| Planned window | YYYY-MM-DD HH:MM - HH:MM (TZ) |
| Systems affected | |
| CAB approval | Pending / Approved (name, date) |

## Description
What is changing and why (e.g., monthly security patching of wave 1 and wave 2 RHEL hosts).

## Pre-checks
- [ ] Backups / snapshots verified
- [ ] `make patch-check` dry run reviewed
- [ ] `scripts/patch_report.sh` baseline saved
- [ ] Stakeholders notified

## Implementation steps
1. `ansible-playbook playbooks/patch.yml`
2. Verify canary host health (wave 1) before wave 2 continues
3. Confirm services and application owners sign off

## Validation
- [ ] `dnf updateinfo list security` shows no remaining Critical/Important items
- [ ] Services running (sshd, chronyd, app-specific)
- [ ] Post-patch compliance scan run (`make scan`)

## Rollback plan
- `dnf history undo <id>` on affected hosts, or restore VM snapshot
- Trigger criteria: service failure not resolved within 30 minutes

## Closure
Result: Successful / Failed / Rolled back. Notes and links to reports.
