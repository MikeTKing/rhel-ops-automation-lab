#!/usr/bin/env bash
# Bootstrap the Ansible control node and distribute an SSH key to managed hosts.
# Runs as root via Vagrant provisioner.
set -euo pipefail

echo "[bootstrap] Installing Ansible and tooling"
dnf -y install ansible-core python3-pip git sshpass openscap-scanner scap-security-guide >/dev/null

echo "[bootstrap] Installing Ansible collections"
sudo -u vagrant ansible-galaxy collection install -r /vagrant/requirements.yml

KEY=/home/vagrant/.ssh/id_ed25519
if [[ ! -f "$KEY" ]]; then
  sudo -u vagrant ssh-keygen -t ed25519 -N "" -f "$KEY" -C "ansible@lab"
fi

# Lab-only: push the key using the default vagrant password.
for host in 192.168.56.11 192.168.56.21 192.168.56.22; do
  sudo -u vagrant sshpass -p vagrant ssh-copy-id \
    -o StrictHostKeyChecking=no -i "${KEY}.pub" "vagrant@${host}" || \
    echo "[bootstrap] WARN: could not copy key to ${host} (VM may not be up yet)"
done

echo "[bootstrap] Done. Try: cd /vagrant && ansible all -m ping"
