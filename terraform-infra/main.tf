terraform {
  required_providers {
    proxmox = {
        source = "bpg/proxmox"
    }
  }
}

provider "proxmox" {
    endpoint = var.endpoint
    api_token = var.api_token
}



resource "proxmox_virtual_environment_vm" "test_vm" {
    name = "jelly-server"
    node_name = var.node_name
    cpu {
      cores = 4
    }
    memory {
      dedicated = 8192
    }
    disk {
      interface = "scsi0"
      datastore_id = "local-lvm"
      size = 50
    }
    network_device {
      bridge = var.network_bridge
    }
}