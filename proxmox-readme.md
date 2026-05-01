# Home Media Server & Download Stack README
## Overview

This repository documents the home media and download infrastructure running on a Dell Mini Server with Proxmox VE 8.1 and Ubuntu 24.04 VMs, plus a Docker container stack for media management and downloads. It includes Jellyfin, Gluetun VPN, qBittorrent, Sonarr, Radarr, and Prowlarr.

## Infrastructure
Dell Mini Server

### Hypervisor: Proxmox VE 8.1

### VMs:

jelly-server — Ubuntu 24.04 VM hosting Jellyfin

Containers: jellyfin, jellyseer

Storage:

4 TB internal media drive (/mnt/media)

Movies: /mnt/media/movie

TV Shows: /mnt/media/tv

Containers: gluetun, qbittorrent, sonarr, radarr, prowlarr

Storage:

2 TB caching drive via USB (/mnt/downloads)

/mnt/downloads/incomplete → active downloads

/mnt/downloads/complete → completed downloads

Docker Stack
Environment Variables

VPN / Gluetun:
V
VPN_SERVICE_PROVIDER=mullvad
VPN_TYPE=wireguard
WIREGUARD_PRIVATE_KEY=<your-44-character-private-key>
WIREGUARD_ADDRESSES=10.68.56.57/32
SERVER_CITIES=Dallas TX
DNS=1.1.1.1,9.9.9.9

PUID / PGID: 1000:1000 (for permissions consistency across containers)

Timezone: TZ=America/Chicago or TZ=Etc/UTC as needed

Directory Mappings
Container	Container Path	Host Path	Notes
Gluetun	/gluetun	/opt/fleet/gluetun	VPN config & logs
qBittorrent	/config	/opt/fleet/qbittorrent	App config
qBittorrent	/downloads	/mnt/downloads	Torrent storage (use /incomplete and /complete)
Sonarr	/config	/opt/fleet/sonarr/data	App config
Sonarr	/tv	/mnt/media/tv	TV library
Sonarr	/downloads	/mnt/downloads	Completed torrents
Radarr	/config	/opt/fleet/radarr/data	App config
Radarr	/movie	/mnt/media/movie	Movie library
Radarr	/downloads	/mnt/downloads	Completed torrents
Prowlarr	/config	/opt/fleet/prowlarr/data	Indexer configuration
Pre-Deployment Steps

Create necessary directories and set permissions:

sudo mkdir -p /mnt/downloads/incomplete /mnt/downloads/complete
sudo mkdir -p /mnt/media/movie /mnt/media/tv
sudo chown -R 1000:1000 /mnt/downloads /mnt/media

Configure .env file for Gluetun:

WIREGUARD_PRIVATE_KEY=<your-44-character-private-key>
DNS=1.1.1.1,9.9.9.9

Map volumes and environment variables in Dockge UI or Docker Compose file.

Network & VPN

Gluetun provides VPN connectivity for all dependent containers (network_mode: service:gluetun).

DNS inside Gluetun must point to external servers (e.g., 1.1.1.1,9.9.9.9) to resolve trackers and indexers.

Verify VPN is active and routing through Docker:

docker exec gluetun ip a        # Check tun0 interface
docker exec qbittorrent wget -qO- https://ifconfig.me  # Check public IP
docker exec qbittorrent ping -c 3 google.com           # Test DNS
Common Issues & Troubleshooting

Stalled torrents / no tracker connectivity

Cause: DNS inside Gluetun set to 127.0.0.1.

Fix: Add DNS=1.1.1.1,9.9.9.9 to environment variables and redeploy.

Wireguard private key error

Cause: Key is not 44 characters long.

Fix: Ensure .env variable is the correct 44-character private key.

Memory allocation not applied

Cause: Memory change done while VM is powered on without ballooning.

Fix: Shutdown and restart VM via CLI:

qm shutdown <VMID>
qm start <VMID>

Gluetun MTU / PMTUD warnings

Usually informational, unless torrents never connect. MTU auto-adjusts to 1320.

Docker exec errors (wg or curl not found)

Some commands are not installed inside containers; use apt update && apt install -y curl in debug containers if needed.

Testing VPN & Stack

Check VPN IP:

docker exec qbittorrent wget -qO- https://ifconfig.me

Check DNS:

docker exec qbittorrent ping -c 3 google.com
docker exec qbittorrent wget -qO- https://api.opentracker.xyz/status

Verify media import:

Sonarr → /tv

Radarr → /movie

Ensure completed torrents are moved to /downloads/complete.

Deployment Notes

Containers inherit Gluetun’s network and DNS.

Use /downloads/incomplete for active torrents, /downloads/complete for completed files to allow Radarr/Sonarr to process them.

Monitor logs for errors and connectivity issues.

This README captures:

Drive mappings

Docker Compose structure

VPN & DNS setup

Common troubleshooting steps

Pre-deployment checklist