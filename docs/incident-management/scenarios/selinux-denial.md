# Runbook: SELinux denial (Apache returns 403)

**Inject:** `make incident SCENARIO=selinux_denial TARGET=app01`
**Suggested priority:** P3 (one service affected, workaround not needed)

## Symptoms
- `systemctl status httpd` is `active (running)`
- From control: `curl -I http://192.168.56.21` returns `403 Forbidden`

## Triage
1. Rule out the obvious first: file permissions (`ls -l /srv/web`), Apache config (`sudo apachectl configtest`), firewall (`sudo firewall-cmd --list-all`)
2. Check Apache's own log: `sudo tail /var/log/httpd/error_log`
3. Check for SELinux denials:
   ```bash
   getenforce
   sudo ausearch -m avc -ts recent
   ls -Zd /srv/web /srv/web/index.html
   ```
4. Compare against a working path: `ls -Zd /var/www/html` shows `httpd_sys_content_t`

## Likely cause
Web content labeled `default_t` instead of `httpd_sys_content_t`, so `httpd_t` is denied.

## Fix (do not disable SELinux)
```bash
sudo semanage fcontext -a -t httpd_sys_content_t "/srv/web(/.*)?"
sudo restorecon -Rv /srv/web
```
`chcon` also works but is lost on a relabel; `semanage fcontext` is the persistent fix.

## Verify
`curl -I http://192.168.56.21` returns `200 OK`; `sudo ausearch -m avc -ts recent` shows no new denials.

## Prevent
- Put web content in standard locations, or add the file context rule in config management
- Test SELinux changes in permissive for one service (`semanage permissive -a httpd_t`), then remove it
