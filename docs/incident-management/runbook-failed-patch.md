# Runbook: Host unhealthy after patching

**Trigger:** Wave 1 validation fails, a host does not return after reboot, or a service is down.

1. **Confirm scope.** Is it one host or many? `ansible all -m ping`
2. **Check console access** (Vagrant: `vagrant ssh <host>` or VirtualBox console) if SSH is down.
3. **Services.** `systemctl --failed`, `journalctl -xb -p err`
4. **SELinux denials.** `ausearch -m avc -ts recent` (fix labels with `restorecon`, do not disable SELinux)
5. **What changed.** `dnf history list` then `dnf history info <id>`
6. **Rollback if needed.** `dnf history undo <id>` or restore VM snapshot
7. **Hold wave 2.** Do not continue patching until root cause is understood.
8. **Document.** Fill in `docs/incident-management/INC-template.md` and link to the CHG record.
