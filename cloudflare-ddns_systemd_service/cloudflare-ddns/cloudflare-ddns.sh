#!/usr/bin/env bash

set -euo pipefail

CONFIG="/etc/cloudflare-ddns/config"
CREDENTIALS="/etc/cloudflare-ddns/credentials"

# Load configuration
if [[ ! -r "$CONFIG" ]]; then
    echo "ERROR: Configuration file not found: $CONFIG"
    exit 1
fi

source "$CONFIG"

# Load credentials
if [[ ! -r "$CREDENTIALS" ]]; then
    echo "ERROR: Credentials file not found: $CREDENTIALS"
    exit 1
fi

source "$CREDENTIALS"

if [[ -z "${CLOUDFLARE_API_TOKEN:-}" ]]; then
    echo "ERROR: CLOUDFLARE_API_TOKEN is not set"
    exit 1
fi

if [[ -z "${ZONE_ID:-}" ]]; then
    echo "ERROR: ZONE_ID is not set"
    exit 1
fi

if [[ -z "${IP_CHECK_URL:-}" ]]; then
    echo "ERROR: IP_CHECK_URL is not set"
    exit 1
fi

CF_API="https://api.cloudflare.com/client/v4"

# Get current public IPv4
CURRENT_IP="$(curl -4 -fsS "$IP_CHECK_URL")"

if [[ ! "$CURRENT_IP" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "ERROR: Invalid public IP returned: $CURRENT_IP"
    exit 1
fi

echo "Current public IP: $CURRENT_IP"

for RECORD_NAME in "${RECORDS[@]}"; do

    RESPONSE="$(
        curl -fsS \
            -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
            -H "Content-Type: application/json" \
            "$CF_API/zones/$ZONE_ID/dns_records?type=A&name=$RECORD_NAME"
    )"

    RECORD_ID="$(printf '%s' "$RESPONSE" | jq -r '.result[0].id // empty')"
    DNS_IP="$(printf '%s' "$RESPONSE" | jq -r '.result[0].content // empty')"

    if [[ -z "$RECORD_ID" ]]; then
        echo "ERROR: Could not find A record: $RECORD_NAME"
        continue
    fi

    if [[ "$DNS_IP" == "$CURRENT_IP" ]]; then
        echo "OK: $RECORD_NAME already points to $CURRENT_IP"
        continue
    fi

    echo "UPDATE: $RECORD_NAME"
    echo "        $DNS_IP -> $CURRENT_IP"

    UPDATE_RESPONSE="$(
        curl -fsS \
            -X PATCH \
            -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"A\",\"name\":\"$RECORD_NAME\",\"content\":\"$CURRENT_IP\"}" \
            "$CF_API/zones/$ZONE_ID/dns_records/$RECORD_ID"
    )"

    SUCCESS="$(printf '%s' "$UPDATE_RESPONSE" | jq -r '.success')"

    if [[ "$SUCCESS" != "true" ]]; then
        echo "ERROR: Cloudflare failed to update $RECORD_NAME"
        echo "$UPDATE_RESPONSE"
        continue
    fi

    echo "SUCCESS: $RECORD_NAME updated"
done