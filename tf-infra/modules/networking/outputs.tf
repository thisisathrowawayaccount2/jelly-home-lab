output "bridge_name" {
  value = proxmox_network_linux_bridge.vmbr.name
}

output "cidr" {
  value = var.linux_bridge_ipv4_cidr.cidr  
}