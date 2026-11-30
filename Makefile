.PHONY: ping baseline patch-check patch scan services ad-join lint

ping:
	ansible all -m ping

baseline:
	ansible-playbook playbooks/baseline.yml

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

lint:
	yamllint .
	ansible-lint
