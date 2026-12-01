# Runbook: DNS failure (BIND down)

**Inject:** `make incident SCENARIO=dns_failure TARGET=infra` (needs `make services` first)
**Suggested priority:** P2 (name resolution is a shared dependency)

## Symptoms
- From control: `dig @192.168.56.11 app01.lab.local +short` returns nothing or times out
- Clients using the lab DNS server cannot resolve names

## Triage
1. Is it the client or the server? Compare: `dig @192.168.56.11 app01.lab.local` and `dig @1.1.1.1 example.com`
2. Can you reach the server at all? `ping 192.168.56.11`, `nc -zv 192.168.56.11 53`
3. On infra: `systemctl status named -l`, `sudo journalctl -u named -n 50 --no-pager`
4. Check the config and zones: `sudo named-checkconf` and `sudo named-checkzone lab.local /var/named/lab.local.zone`
5. Check the firewall: `sudo firewall-cmd --list-services` includes `dns`

## Likely cause
The `named` service is stopped.

## Fix
`sudo systemctl start named` and `sudo systemctl enable named`. If it fails to start, fix whatever `named-checkconf` or `named-checkzone` reports first.

## Verify
`dig @192.168.56.11 app01.lab.local +short` returns `192.168.56.21`, and reverse lookup works: `dig @192.168.56.11 -x 192.168.56.21 +short`.

## Prevent
- Monitor the DNS service and a test query, not just the process
- Run a second resolver and list both in DHCP and client config
- Validate zones (`named-checkzone`) before reload
