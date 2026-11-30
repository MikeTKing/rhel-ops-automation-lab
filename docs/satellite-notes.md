# Red Hat Satellite notes

Satellite needs a licensed subscription and about 20 GB RAM, so it is not part of the default lab.
Options for hands-on practice:

- **Foreman + Katello** (upstream of Satellite) on a larger VM, same concepts: products, repositories, content views, lifecycle environments, activation keys.
- Use the free **Red Hat Developer subscription** for RHEL itself, and study Satellite via Red Hat's docs and free learning paths.

## Concepts to be able to explain
- **Content view**: a frozen snapshot of repositories, promoted through lifecycle environments (Dev -> Test -> Prod).
- **Activation key**: pre-bundles subscriptions, content view, and environment for registration.
- **Errata**: security, bugfix, and enhancement advisories; applied per host or via host collections.
- **Remote execution**: run jobs (including Ansible roles) on registered hosts.

The `satellite_client` role and `playbooks/satellite_register.yml` register a host once `satellite_server`, `satellite_org`, and `satellite_activation_key` are set.
