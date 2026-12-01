# RHEL Ops Automation Lab
#
# Four VMs:
#   control  - Ansible control node (also runs the compliance/patch reports)
#   infra    - DNS (BIND), DHCP, NFS, Samba
#   app01    - managed RHEL-family host (patch + harden target)
#   app02    - managed RHEL-family host (patch + harden target)
#
# BOX options:
#   generic/rhel9        Real RHEL 9. Needs a free Red Hat Developer subscription
#                        (https://developers.redhat.com) - set RH_USER / RH_PASS env vars.
#   almalinux/9          Binary-compatible, no subscription needed (default).
#   rockylinux/9         Same idea.
#
# Usage:  BOX=generic/rhel9 RH_USER=you RH_PASS=secret vagrant up

BOX     = ENV.fetch("BOX", "almalinux/9")
RH_USER = ENV["RH_USER"]
RH_PASS = ENV["RH_PASS"]

NODES = {
  "control" => { ip: "192.168.56.10", mem: 2048, cpus: 2 },
  "infra"   => { ip: "192.168.56.11", mem: 1536, cpus: 1 },
  "app01"   => { ip: "192.168.56.21", mem: 1024, cpus: 1 },
  "app02"   => { ip: "192.168.56.22", mem: 1024, cpus: 1 },
}

Vagrant.configure("2") do |config|
  config.vm.box = BOX
  config.vm.synced_folder ".", "/vagrant"

  NODES.each do |name, cfg|
    config.vm.define name do |node|
      node.vm.hostname = "#{name}.lab.local"
      node.vm.network "private_network", ip: cfg[:ip]

      node.vm.provider "virtualbox" do |vb|
        vb.name   = "rhel-lab-#{name}"
        vb.memory = cfg[:mem]
        vb.cpus   = cfg[:cpus]
      end

      # Register real RHEL if credentials were supplied
      if BOX.include?("rhel") && RH_USER && RH_PASS
        node.vm.provision "shell", inline: <<-SHELL
          subscription-manager status >/dev/null 2>&1 || \
            subscription-manager register --username '#{RH_USER}' --password '#{RH_PASS}' --auto-attach
        SHELL
      end

      # Control node bootstraps Ansible and an SSH key to reach the others
      # Control node (provisioned first) creates the lab key; every other node authorizes it
      if name == "control"
        node.vm.provision "shell", path: "scripts/bootstrap_control.sh"
      else
        node.vm.provision "shell", path: "scripts/authorize_key.sh"
      end
    end
  end
end
