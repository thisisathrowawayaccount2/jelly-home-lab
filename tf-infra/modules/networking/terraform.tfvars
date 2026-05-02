variable "node_name" {
  default = "pve"
}

variable "linux_bridge_network_name" {
  default = "vmbr69"
}

variable "linux_bridge_ipv4_cidr" {
  default = "192.168.1.0/24"
}

variable "vlan_name" {
    default = "vlan22"
}

variable "vlan" {
  default = "22"
}