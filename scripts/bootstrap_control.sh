#!/usr/bin/env bash
# Bootstrap the Ansible control node and publish its SSH public key.
# Runs as root via Vagrant provisioner. The other VMs pick the key up from the
# shared folder (.keys/control.pub) with scripts/authorize_key.sh.
set -euo pipefail

echo "[bootstrap] Installing Ansible and tooling"
dnf -y install ansible-core make python3-pip git openscap-scanner scap-security-guide >/dev/null

echo "[bootstrap] Installing Ansible collections"
sudo -u vagrant ansible-galaxy collection install -r /vagrant/requirements.yml

KEY=/home/vagrant/.ssh/id_ed25519
if [[ ! -f "$KEY" ]]; then
  sudo -u vagrant ssh-keygen -t ed25519 -N "" -f "$KEY" -C "ansible@lab"
fi

echo "[bootstrap] Publishing the public key to the shared folder"
mkdir -p /vagrant/.keys
cp "${KEY}.pub" /vagrant/.keys/control.pub

# Let the control node log in to itself as well
AUTH=/home/vagrant/.ssh/authorized_keys
touch "$AUTH"
grep -qF "$(cat "${KEY}.pub")" "$AUTH" || cat "${KEY}.pub" >> "$AUTH"
chown vagrant:vagrant "$AUTH"
chmod 600 "$AUTH"

echo "[bootstrap] Done. Try: cd /vagrant && make ping"
