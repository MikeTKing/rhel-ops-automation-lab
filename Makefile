# Ansible ignores ansible.cfg in world-writable dirs (VirtualBox shared folders), so point at it explicitly.
export ANSIBLE_CONFIG := $(CURDIR)/ansible.cfg

.PHONY: ping baseline harden patch-check patch scan services ad-join lint dashboard incident

# Incident practice: make incident SCENARIO=disk_full TARGET=app01 [ACTION=fix]
ACTION ?= inject

ping:
	ansible all -m ping

baseline:
	ansible-playbook playbooks/baseline.yml

harden:
	ansible-playbook playbooks/harden.yml

patch-check:
	ansible-playbook playbooks/patch.yml --check --diff

patch:
	ansible-playbook playbooks/patch.yml

scan:
	ansible-playbook playbooks/compliance.yml

services:
	ansible-playbook playbooks/infra_services.yml

ad-join:
	ansible-playbook playbooks/ad_join.yml -e @inventory/ad_vars.yml --ask-vault-pass

dashboard:
	python3 scripts/build_dashboard.py reports/oscap --patch-dir reports/patch --out reports/dashboard.html

incident:
	@test -n "$(SCENARIO)" -a -n "$(TARGET)" || { echo "Usage: make incident SCENARIO=<disk_full|service_down|selinux_denial|dns_failure> TARGET=<host> [ACTION=fix]"; exit 1; }
	ansible-playbook playbooks/incident_sim.yml -e scenario=$(SCENARIO) -e target=$(TARGET) -e incident_sim_action=$(ACTION)

lint:
	yamllint .
	ansible-lint
