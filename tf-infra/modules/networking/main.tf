resource "proxmox_network_linux_bridge" "vmbr69" {
  node_name = var.node_name
  name      = var.linux_bridge_network_name
  address   = var.linux_bridge_ipv4_cidr
  autostart = true
}

resource "proxmox_virtual_environment_network_linux_vlan" "vlan22" {
  node_name = var.node_name
  name      = var.vlan_name
  autostart = true
  vlan      = var.vlan
}