# RHEL Ops Automation Lab

A hands-on lab that automates the day-to-day work of a Linux systems engineer: build and harden RHEL servers, patch them in waves, scan for compliance, run core network services, and document everything the way an ITSM shop would.

## Skills demonstrated

| Skill | Where |
|---|---|
| Red Hat Enterprise Linux | `Vagrantfile` (RHEL 9 or AlmaLinux/Rocky 9), `roles/baseline` |
| Ansible / AAP | `roles/`, `playbooks/`, `inventory/` (AAP-ready structure) |
| Patching & vulnerability mgmt | `roles/patching`, `playbooks/patch.yml`, `roles/openscap`, `scripts/vuln_report.py` |
| Red Hat Satellite | `roles/satellite_client`, `docs/satellite-notes.md` |
| Bash scripting | `scripts/patch_report.sh`, `scripts/bootstrap_control.sh` |
| Python scripting | `scripts/vuln_report.py` |
| Active Directory | `roles/ad_join`, `docs/ad-integration.md` |
| NFS / Samba / DNS / DHCP | `roles/nfs_server`, `nfs_client`, `samba_server`, `dns_bind`, `dhcp_server` |
| Cyber security / compliance | SSH/SELinux/auditd hardening, OpenSCAP CIS profile scans |
| Change management | `docs/change-management/CHG-template.md`, canary-wave patching |
| Incident management | `docs/incident-management/` (template + runbook) |
| Remedy / Helix | Templates mirror ITSM ticket fields (see below) |

## Lab layout

| VM | IP | Role |
|---|---|---|
| control | 192.168.56.10 | Ansible control node |
| infra | 192.168.56.11 | DNS, DHCP, NFS, Samba |
| app01 | 192.168.56.21 | Managed host, patch wave 1 (canary) |
| app02 | 192.168.56.22 | Managed host, patch wave 2 |

## Quick start

```bash
# Default uses AlmaLinux 9 (no subscription). For real RHEL:
#   BOX=generic/rhel9 RH_USER=<dev-account> RH_PASS=<password> vagrant up
vagrant up
vagrant ssh control
cd /vagrant
make ping
make baseline      # harden all hosts
make services      # DNS, DHCP, NFS, Samba on infra; NFS mount on apps
make patch-check   # dry run
make patch         # canary wave, validate, then wave 2
make scan          # OpenSCAP CIS scan, reports land in reports/oscap/
python3 scripts/vuln_report.py reports/oscap --csv reports/failed_rules.csv
```

Requires about 6 GB free RAM, VirtualBox, and Vagrant. Run the DHCP role only on the isolated host-only network.

## Suggested workflow (change + incident practice)

1. Open a change from `docs/change-management/CHG-template.md`.
2. Run `make patch-check`, attach the output.
3. Run `make patch`; the playbook halts wave 2 if the canary fails.
4. Run `make scan` and compare compliance scores before and after.
5. If something breaks, follow `docs/incident-management/runbook-failed-patch.md` and fill out an INC record.

## Using Ansible Automation Platform

The repo is structured so it can be imported as an AAP project: set `inventory/hosts.yml` as an inventory source, create job templates from the playbooks (`patch.yml` with a "check" survey for dry runs), and attach a credential for the vagrant user or your SSH key.

## Roadmap

- [ ] Add Windows Server AD DC and complete the `ad_join` test
- [ ] Foreman/Katello VM for Satellite practice
- [ ] Molecule tests for roles
- [ ] Ship OpenSCAP results to a dashboard

## Notes
- Lab credentials (vagrant/vagrant) and key distribution are for local use only.
- DHCP and DNS roles are designed for an isolated host-only network.
- Roles are written against RHEL 9 conventions; test on your target version.
