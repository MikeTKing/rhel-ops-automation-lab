# RHEL Ops Automation Lab

A hands-on lab that automates the day-to-day work of a Linux systems engineer: build and harden RHEL servers, patch them in waves, scan for compliance, run core network services, and document everything the way an ITSM shop would.

Practiced so far: [INC-2026-001](docs/incident-management/records/INC-2026-001.md) (SELinux label causing Apache 403) and [INC-2026-002](docs/incident-management/records/INC-2026-002.md) (named stopped, internal DNS down).

## Results

A CIS Level 1 scan before and after one round of Ansible remediation (`make harden`):

| Metric | Before | After |
|---|---|---|
| Average compliance score | 59.3% | 67.0% |
| High-severity failures | 12 | 4 |
| Low-severity failures | 33 | 9 |

The 4 remaining high-severity findings are the grub boot loader password on each host, left out on purpose: the VMs are throwaway and must reboot unattended. Other accepted exceptions are `/tmp` on a separate partition, rpcbind (the NFS server needs it) and the bind package on the DNS server.

For the full interactive dashboard, download [`dashboard-after-hardening.html`](docs/sample-reports/dashboard-after-hardening.html) (use the download button on the file page) and open it in a browser. It's a single self-contained file.

### Before

![Compliance dashboard before hardening: 59.3% average score, 12 high-severity failures](docs/images/dashboard-before.png)

### After

![Compliance dashboard after hardening: 67.0% average score, +7.7 points vs baseline, 4 high-severity failures](docs/images/dashboard-after-summary.png)

![Host summary with per-host score change and the remaining high-severity finding](docs/images/dashboard-after-hosts-and-high.png)

![Baseline host summary before hardening](docs/images/dashboard-before-host-summary.png)

![Remaining low-severity findings, all accepted exceptions](docs/images/dashboard-after-low-findings.png)

## Skills demonstrated

| Skill | Where |
|---|---|
| Red Hat Enterprise Linux | `Vagrantfile` (RHEL 9 or AlmaLinux/Rocky 9), `roles/baseline` |
| Ansible / AAP | `roles/`, `playbooks/`, `inventory/` (AAP-ready structure) |
| Patching & vulnerability mgmt | `roles/patching`, `playbooks/patch.yml`, `roles/openscap`, `scripts/vuln_report.py` |
| Red Hat Satellite | `roles/satellite_client`, `docs/satellite-notes.md` |
| Bash scripting | `scripts/patch_report.sh`, `scripts/bootstrap_control.sh` |
| Python scripting | `scripts/vuln_report.py`, `scripts/build_dashboard.py`, `scripts/new_incident.py` |
| Active Directory | `roles/ad_join`, `docs/ad-integration.md` |
| NFS / Samba / DNS / DHCP | `roles/nfs_server`, `nfs_client`, `samba_server`, `dns_bind`, `dhcp_server` |
| Cyber security / compliance | SSH/SELinux/auditd hardening, OpenSCAP CIS profile scans, HTML compliance dashboard |
| Security compliance | `roles/cis_hardening`, OpenSCAP before/after scores in `docs/sample-reports/` |
| Change management | `docs/change-management/CHG-template.md`, canary-wave patching |
| Incident management | `roles/incident_sim` (4 break/fix scenarios), runbooks in `docs/incident-management/`, `scripts/new_incident.py` |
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
make harden        # CIS remediations from the first scan
make services      # DNS, DHCP, NFS, Samba on infra; NFS mount on apps
make patch-check   # dry run
make patch         # canary wave, validate, then wave 2
make scan          # OpenSCAP CIS scan, reports land in reports/oscap/
python3 scripts/vuln_report.py reports/oscap --csv reports/failed_rules.csv
make dashboard     # builds reports/dashboard.html (open it in your browser on Windows/Mac)
```

Requires about 6 GB free RAM, VirtualBox, and Vagrant. Run the DHCP role only on the isolated host-only network.

## Suggested workflow (change + incident practice)

1. Open a change from `docs/change-management/CHG-template.md`.
2. Run `make patch-check`, attach the output.
3. Run `make patch`; the playbook halts wave 2 if the canary fails.
4. Run `make scan` and compare compliance scores before and after.
5. If something breaks, follow `docs/incident-management/runbook-failed-patch.md` and fill out an INC record.

## Compliance and patch dashboard

`make dashboard` turns the OpenSCAP results and patch reports into one self-contained HTML page: average score, score per host, failed rules by severity, a host summary table, and a searchable list of failed rules. It supports light and dark mode and works offline, so you can attach it to a change record.

To show improvement, keep the first scan as a baseline, then compare after hardening:

```bash
make scan && cp -r reports/oscap reports/oscap-before     # before hardening
# ...fix findings, run make harden, then rerun make scan...
python3 scripts/build_dashboard.py reports/oscap --patch-dir reports/patch --baseline reports/oscap-before
```

The score is passed rules divided by passed plus failed. Advisories are the security errata that were pending when the patch run started.

## Incident simulation

Break the lab on purpose, diagnose it, fix it, and document it.

```bash
python3 scripts/new_incident.py --summary "Apache 403 on app01" --priority P3 --ci app01
make incident SCENARIO=selinux_denial TARGET=app01           # break it
make incident SCENARIO=selinux_denial TARGET=app01 ACTION=fix  # answer key, use last
```

Scenarios: `disk_full`, `service_down`, `selinux_denial`, `dns_failure`. Each has a runbook with triage steps in `docs/incident-management/scenarios/`; see `docs/incident-management/README.md` for the practice workflow. Try `service_down` on app01 and then run `make patch` to see the canary check hold back wave 2.

The simulation only runs against the lab hosts and refuses anything else.

## Using Ansible Automation Platform

The repo is structured so it can be imported as an AAP project: set `inventory/hosts.yml` as an inventory source, create job templates from the playbooks (`patch.yml` with a "check" survey for dry runs), and attach a credential for the vagrant user or your SSH key.

## Roadmap

- [ ] Add Windows Server AD DC and complete the `ad_join` test
- [ ] Foreman/Katello VM for Satellite practice
- [ ] Molecule tests for roles
- [ ] Track compliance scores over time (trend line in the dashboard)

## Notes
- Lab credentials (vagrant/vagrant) and key distribution are for local use only.
- DHCP and DNS roles are designed for an isolated host-only network.
- Roles are written against RHEL 9 conventions; test on your target version.
