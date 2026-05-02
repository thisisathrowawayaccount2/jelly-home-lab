provider "proxmox" {
    endpoint  = var.proxmox-ve-endpoint
    insecure  = true
    api_token = var.tf-user-api_token

# ssh {
#     agent     = true
#   }
}