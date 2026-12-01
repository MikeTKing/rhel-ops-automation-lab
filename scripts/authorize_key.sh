#!/usr/bin/env bash
# Authorize the control node's SSH key for the vagrant user (lab use only).
# Runs as root via Vagrant provisioner on every non-control VM.
set -euo pipefail

PUB=/vagrant/.keys/control.pub
AUTH=/home/vagrant/.ssh/authorized_keys

if [[ ! -f "$PUB" ]]; then
  echo "[authorize_key] $PUB not found. Bring up 'control' first, then run: vagrant provision <name>"
  exit 0
fi

install -d -m 700 -o vagrant -g vagrant /home/vagrant/.ssh
touch "$AUTH"
grep -qF "$(cat "$PUB")" "$AUTH" || cat "$PUB" >> "$AUTH"
chown vagrant:vagrant "$AUTH"
chmod 600 "$AUTH"
echo "[authorize_key] Control node key authorized."
