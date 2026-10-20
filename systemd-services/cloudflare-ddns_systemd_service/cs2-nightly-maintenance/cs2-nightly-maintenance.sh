#!/usr/bin/env bash
set -Eeuo pipefail

CONTAINER="cs2-dedicated"
EXPECTED_IMAGE="joedwards32/cs2"
RESTART_TIMEOUT=30
STARTUP_TIMEOUT=120
STABILIZE_SECONDS=15

log() {
    printf '[%s] %s\n' "$(date --iso-8601=seconds)" "$*"
}

fail() {
    log "ERROR: $*"
    exit 1
}

log "Starting nightly CS2 maintenance."

# Ensure Docker is available.
systemctl is-active --quiet docker ||
    fail "Docker service is not active."

# Ensure the expected container exists.
docker inspect "$CONTAINER" >/dev/null 2>&1 ||
    fail "Container '$CONTAINER' does not exist."

# Guard against accidentally restarting a different container.
IMAGE="$(docker inspect --format '{{.Config.Image}}' "$CONTAINER")"
case "$IMAGE" in
    "$EXPECTED_IMAGE"|"$EXPECTED_IMAGE":*)
        log "Verified container image: $IMAGE"
        ;;
    *)
        fail "Unexpected image '$IMAGE'; expected '$EXPECTED_IMAGE'."
        ;;
esac

BEFORE="$(docker inspect --format '{{.State.Status}}' "$CONTAINER")"
log "Container state before maintenance: $BEFORE"

# Restart the container. Its startup process handles CS2 update checks.
log "Restarting $CONTAINER (timeout ${RESTART_TIMEOUT}s)."
docker restart --time "$RESTART_TIMEOUT" "$CONTAINER" >/dev/null

# Wait for Docker to report the container as running.
deadline=$((SECONDS + STARTUP_TIMEOUT))
while (( SECONDS < deadline )); do
    STATE="$(docker inspect --format '{{.State.Status}}' "$CONTAINER" 2>/dev/null || true)"

    if [[ "$STATE" == "running" ]]; then
        break
    fi

    if [[ "$STATE" == "exited" || "$STATE" == "dead" ]]; then
        fail "Container entered state '$STATE' during startup."
    fi

    sleep 3
done

STATE="$(docker inspect --format '{{.State.Status}}' "$CONTAINER")"
[[ "$STATE" == "running" ]] ||
    fail "Container did not reach running state within ${STARTUP_TIMEOUT}s."

log "Container is running; allowing ${STABILIZE_SECONDS}s to stabilize."
sleep "$STABILIZE_SECONDS"

# Verify that it stayed running.
STATE="$(docker inspect --format '{{.State.Status}}' "$CONTAINER")"
[[ "$STATE" == "running" ]] ||
    fail "Container stopped during stabilization; state='$STATE'."

log "SUCCESS: $CONTAINER is running after nightly maintenance."