# Active Directory Integration

RHEL hosts join AD with `realmd` + `sssd` (role: `ad_join`).

## Lab options
- **Windows Server evaluation VM** (180-day eval from Microsoft) promoted to a domain controller.
- **Samba AD DC** on a spare VM (`samba-tool domain provision`) if you prefer all-Linux.

## Steps
1. Point DNS at the DC (set the DC IP as the nameserver on app hosts, or add a conditional forwarder in BIND).
2. Copy `inventory/ad_vars.example.yml` to `inventory/ad_vars.yml`, fill it in, then `ansible-vault encrypt inventory/ad_vars.yml`.
3. `make ad-join`
4. Verify: `realm list`, `id user@yourdomain`, `ssh user@yourdomain@app01`.

## Troubleshooting
- Time skew > 5 min breaks Kerberos: check `chronyc tracking`.
- `realm discover <domain>` failing usually means DNS (SRV records) is wrong.
- `sssctl domain-status <domain>` and `/var/log/sssd/` for auth issues.
