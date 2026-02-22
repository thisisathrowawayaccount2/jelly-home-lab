# Jellyfin Proxmox Homelab General Information 

##  Unattended Upgrades 

The current configuration of unattended upgrades leverages an override to set the time and and frequency of upgrades. 

Both servers have the **unattended-upgrades** & **apt-listchanges** pacakges installed

```bash
sudo apt install unattended-upgrades apt-listchanges -y 
```

The overrides are configured like so:

```bash
[Timer]
OnCalendar=
OnCalendar=Sun 09:00 #jelly-server example
Persistent=true
```

#### jelly-server
 -  Upgrades run once a week
     - Sundays at 0300 CST

#### docker-server
 -  Upgrades run once a week
     - Sundays at 0400 CST

## 