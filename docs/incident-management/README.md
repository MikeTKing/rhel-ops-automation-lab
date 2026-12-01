# Incident practice

Four break/fix scenarios you can inject into the lab, diagnose, fix, and document.

| Scenario | Target | Needs first | Symptom you will see |
|---|---|---|---|
| `disk_full` | app01 / app02 | nothing | `/var` at 100%, writes and `dnf` fail |
| `service_down` | app01 / app02 | `make baseline` | chronyd will not start (and the patch canary check fails) |
| `selinux_denial` | app01 / app02 | `make baseline` | Apache is running but returns 403 |
| `dns_failure` | infra | `make services` | lookups against the DNS server time out |

## How to practice

1. Open a ticket first: `python3 scripts/new_incident.py --summary "..." --priority P2 --ci app01`
2. Inject: `make incident SCENARIO=disk_full TARGET=app01`
3. Work it like a real incident. Try before opening the runbook in `scenarios/`. Time yourself.
4. Fill in the ticket as you go: timeline, commands you ran, root cause, fix, prevention.
5. Reset: `make incident SCENARIO=disk_full TARGET=app01 ACTION=fix` (the `fix` action is the answer key, so use it last).

`reports/incidents/journal.log` records when each scenario was injected or fixed, which helps with your timeline.

## Runbooks
- [Disk full](scenarios/disk-full.md)
- [Service down](scenarios/service-down.md)
- [SELinux denial](scenarios/selinux-denial.md)
- [DNS failure](scenarios/dns-failure.md)
- [Host unhealthy after patching](runbook-failed-patch.md)

## Records
Tickets created by `new_incident.py` go in `records/`. Keep your real ones; they make good interview stories.
