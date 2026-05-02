terraform {
    required_providers {
      proxmox   = {
        source  = "bpg/proxmox"
        version = "0.104.0"
    }
  }
}

provider "proxmox" {
  proxmox_api_url          = var.api_url
  proxmox_api_token_id     = var.api_token_id
  proxmox_api_token_secret = var.api_token_secret
  pm_tls_insecure          = true
}