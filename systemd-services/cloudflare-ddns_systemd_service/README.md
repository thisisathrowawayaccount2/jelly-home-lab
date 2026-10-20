# Cloudflare Dynamic DNS

Automated Dynamic DNS updater for the homelab's Cloudflare-managed DNS zone.

The updater runs on `jelly-server` and periodically checks the home's public IPv4 address. If the address changes, it updates the managed Cloudflare A records automatically.

This eliminates the need to manually update DNS records when the ISP assigns a new public IPv4 address.

---

## Architecture

```text
                     Internet
                        │
                        ▼
                 ┌─────────────┐
                 │  AT&T WAN   │
                 │ Public IPv4 │
                 └──────┬──────┘
                        │
                        │ Current public IP
                        ▼
                 ┌─────────────┐
                 │ jelly-server│
                 │             │
                 │ DDNS Script │
                 └──────┬──────┘
                        │
                        │ Cloudflare API
                        ▼
                 ┌─────────────┐
                 │  Cloudflare │
                 │     DNS     │
                 └─────────────┘
```

The updater does **not** proxy traffic or alter network routing. Its only responsibility is keeping selected DNS A records synchronized with the current public IPv4 address.

---

## Managed DNS Records

The updater currently manages these records:

| Hostname                           | Record Type |
| ---------------------------------- | ----------- |
| `<YOUR_RECORD.com>`       | A           |
| `<YOUR_RECORD.com>`     | A           |
| `<YOUR_RECORD.com>` | A           |

The CS2 record is intentionally **DNS-only** in Cloudflare.

Standard Cloudflare proxying is not used for the CS2 game server because the service uses UDP traffic rather than HTTP/HTTPS.

Web services may be placed behind Cloudflare's proxy in a later networking/security phase.

---

## Repository Contents

```text
cloudflare-ddns/
├── cloudflare-ddns.sh
├── cloudflare-ddns.service
├── cloudflare-ddns.timer
├── config.example
└── README.md
```

### `cloudflare-ddns.sh`

Main updater script.

Responsibilities:

1. Load configuration.
2. Load the Cloudflare API token.
3. Determine the current public IPv4 address.
4. Query Cloudflare for each managed A record.
5. Compare the Cloudflare address with the current WAN address.
6. Update the record only when the addresses differ.
7. Log the result.

### `config.example`

Non-secret configuration template.

Contains:

* Cloudflare Zone ID
* DNS records managed by the updater
* Public IP detection endpoint

The real configuration is stored locally on the server and is **not committed to Git**.

### `cloudflare-ddns.service`

Systemd `oneshot` service used to execute the updater.

### `cloudflare-ddns.timer`

Systemd timer that automatically executes the updater every five minutes.

---

# Server Configuration

The runtime configuration lives outside the Git repository.

Directory:

```text
/etc/cloudflare-ddns/
```

Expected contents:

```text
/etc/cloudflare-ddns/
├── config
└── credentials
```

## Configuration

The server's `config` file is based on `config.example`.

Example:

```bash
ZONE_ID="CLOUDFLARE_ZONE_ID"

RECORDS=(
    "<YOUR_RECORD.com>"
    "<YOUR_RECORD.com>"
    "<YOUR_RECORD.com>"
)

IP_CHECK_URL="https://api.ipify.org"
```

The actual `config` file is intentionally kept outside Git because it represents the live server configuration.

## Credentials

The Cloudflare API token is stored separately:

```text
/etc/cloudflare-ddns/credentials
```

Example structure:

```bash
CLOUDFLARE_API_TOKEN='YOUR_TOKEN_HERE'
```

The API token must **never** be committed to Git.

Recommended permissions:

```text
root:root
600
```

Verify with:

```bash
sudo stat -c '%U:%G %a %n' /etc/cloudflare-ddns/credentials
```

Expected:

```text
root:root 600 /etc/cloudflare-ddns/credentials
```

The API token should have only the Cloudflare permissions necessary to read and modify DNS records for the relevant zone.

---

# Installed Files

The following files are installed on `jelly-server`:

```text
/usr/local/sbin/cloudflare-ddns.sh
/etc/systemd/system/cloudflare-ddns.service
/etc/systemd/system/cloudflare-ddns.timer
/etc/cloudflare-ddns/config
/etc/cloudflare-ddns/credentials
```

The updater script should be executable and root-owned:

```bash
sudo chmod 700 /usr/local/sbin/cloudflare-ddns.sh
```

---

# Systemd Operation

The updater is executed by:

```text
cloudflare-ddns.service
```

The timer:

```text
cloudflare-ddns.timer
```

runs the service:

* 2 minutes after boot
* Every 5 minutes thereafter

The timer does not continuously run the script. Each execution starts the service, performs the DNS check/update, and exits.

If the public IP has not changed, no Cloudflare DNS update is performed.

---

# Checking the Timer

Check whether the timer is active:

```bash
systemctl status cloudflare-ddns.timer
```

List the scheduled execution:

```bash
systemctl list-timers cloudflare-ddns.timer
```

Expected state:

```text
active (waiting)
```

---

# Checking Logs

View all DDNS service executions:

```bash
sudo journalctl -u cloudflare-ddns.service
```

View the most recent entries:

```bash
sudo journalctl -u cloudflare-ddns.service -n 20
```

Follow executions in real time:

```bash
sudo journalctl -u cloudflare-ddns.service -f
```

A normal run should resemble:

```text
Current public IP: 68.74.104.11
OK: <YOUR_RECORD.com> already points to 68.74.104.11
OK: <YOUR_RECORD.com> already points to 68.74.104.11
OK: <YOUR_RECORD.com> already points to 68.74.104.11
```

When the public IP changes, the log should instead show an update:

```text
Current public IP: NEW.PUBLIC.IP
UPDATE: <YOUR_RECORD.com>
        OLD.PUBLIC.IP -> NEW.PUBLIC.IP
SUCCESS: <YOUR_RECORD.com> updated
```

---

# Manual Execution

The updater can be safely executed manually at any time:

```bash
sudo /usr/local/sbin/cloudflare-ddns.sh
```

A normal execution is idempotent. If the Cloudflare records already contain the current public IP, no changes are made.

Before manually executing a modified script, perform a Bash syntax check:

```bash
sudo bash -n /usr/local/sbin/cloudflare-ddns.sh
```

No output indicates that Bash accepted the script syntax.

---

# Deployment / Rebuild Procedure

This section describes how to restore the DDNS system on a rebuilt server.

## 1. Install required packages

The updater requires:

```bash
curl
jq
```

Install them with:

```bash
sudo apt update
sudo apt install -y curl jq
```

## 2. Create the runtime directory

```bash
sudo mkdir -p /etc/cloudflare-ddns
sudo chmod 700 /etc/cloudflare-ddns
```

## 3. Install the configuration

Copy the repository's configuration template:

```bash
sudo cp config.example /etc/cloudflare-ddns/config
```

Edit as required:

```bash
sudo nano /etc/cloudflare-ddns/config
```

## 4. Restore the Cloudflare credentials

Create:

```bash
sudo nano /etc/cloudflare-ddns/credentials
```

Add:

```bash
CLOUDFLARE_API_TOKEN='YOUR_TOKEN_HERE'
```

Then:

```bash
sudo chown root:root /etc/cloudflare-ddns/credentials
sudo chmod 600 /etc/cloudflare-ddns/credentials
```

## 5. Install the updater

```bash
sudo cp cloudflare-ddns.sh /usr/local/sbin/cloudflare-ddns.sh
sudo chown root:root /usr/local/sbin/cloudflare-ddns.sh
sudo chmod 700 /usr/local/sbin/cloudflare-ddns.sh
```

## 6. Install the systemd units

```bash
sudo cp cloudflare-ddns.service /etc/systemd/system/
sudo cp cloudflare-ddns.timer /etc/systemd/system/
```

Reload systemd:

```bash
sudo systemctl daemon-reload
```

## 7. Test the updater

Run:

```bash
sudo /usr/local/sbin/cloudflare-ddns.sh
```

Confirm that all managed records are correct.

## 8. Enable the timer

```bash
sudo systemctl enable --now cloudflare-ddns.timer
```

Verify:

```bash
systemctl status cloudflare-ddns.timer
```

---

# Security Considerations

## API Token

The Cloudflare API token is the only secret required by this system.

It must:

* Never be committed to Git.
* Never be placed in `cloudflare-ddns.sh`.
* Never be placed in `config.example`.
* Never be included in documentation.
* Remain readable only by root.

The token should use the minimum Cloudflare permissions necessary for this application.

## Git

The following files are safe to commit:

```text
cloudflare-ddns.sh
cloudflare-ddns.service
cloudflare-ddns.timer
config.example
README.md
```

The following files should **not** be committed:

```text
config
credentials
```

If local runtime configuration is ever copied into the repository directory, make sure it is excluded by `.gitignore`.

Recommended entries:

```gitignore
# Cloudflare DDNS runtime configuration
config
credentials
```

If these filenames could conflict with other repository files, use a more specific structure such as:

```gitignore
systemd/cloudflare-ddns/config
systemd/cloudflare-ddns/credentials
```

---

# Troubleshooting

## Service reports that the API token is missing

Check that the credentials file exists:

```bash
sudo ls -l /etc/cloudflare-ddns/credentials
```

Check that the variable exists without displaying the secret:

```bash
sudo bash -c '
source /etc/cloudflare-ddns/credentials
if [[ -n "${CLOUDFLARE_API_TOKEN:-}" ]]; then
    echo "Token loaded successfully"
else
    echo "Token NOT loaded"
fi
'
```

## Timer is not running

Check:

```bash
systemctl status cloudflare-ddns.timer
```

Reload systemd if the unit files were recently changed:

```bash
sudo systemctl daemon-reload
```

Then:

```bash
sudo systemctl restart cloudflare-ddns.timer
```

## Service fails

Check:

```bash
sudo systemctl status cloudflare-ddns.service
```

and:

```bash
sudo journalctl -u cloudflare-ddns.service -n 50
```

## Test the script without systemd

```bash
sudo /usr/local/sbin/cloudflare-ddns.sh
```

## Verify public IP manually

```bash
curl -4 https://api.ipify.org
echo
```

## Verify DNS

```bash
dig +short <YOUR_RECORD.com>
```

The DNS-only records should resolve to the current public IPv4 address.

---

# Current State

**Phase I — Cloudflare Dynamic DNS: Complete**

Current implementation:

* Cloudflare is authoritative DNS for `skinner-media.com`.
* `jelly-server` runs the DDNS updater.
* Public IPv4 is detected automatically.
* Three A records are automatically synchronized.
* Updates occur every five minutes.
* API credentials remain outside Git.
* Execution is managed by systemd.
* Execution history is available through `journalctl`.

Future networking work may include:

**Phase II — Cloudflare Proxy**

Evaluate which HTTP/HTTPS services should use Cloudflare's orange-cloud proxy.

**Phase III — Cloudflare ↔ Nginx Proxy Manager TLS**

Configure secure TLS between Cloudflare and the homelab reverse proxy.

**Phase IV —**
