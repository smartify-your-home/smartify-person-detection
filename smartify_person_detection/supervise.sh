#!/bin/sh
# Keeps the detection process running and stops cleanly on SIGTERM/SIGINT.
#
# run.sh replaces itself with this script (exec), so it runs as PID 1 of the
# container. A shell as PID 1 ignores SIGTERM unless it installs a handler;
# Docker then kills the container after the stop timeout (exit 137) and the
# Supervisor reports the app as "error" instead of "stopped".
#
# Usage: supervise.sh COMMAND [ARGS...]
set -u

if [ "$#" -eq 0 ]; then
    echo "supervise.sh: kein Befehl angegeben" >&2
    exit 2
fi

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S%z')] [Smartify Person Detection] $*"
}

stop_requested=0
child=0

request_stop() {
    stop_requested=1
    if [ "$child" -ne 0 ]; then
        kill -TERM "$child" 2>/dev/null
    fi
}

trap request_stop TERM INT

while [ "$stop_requested" -eq 0 ]; do
    "$@" &
    child=$!
    # wait returns early when a trapped signal arrives; wait again until the
    # child has really exited so its last writes are complete.
    wait "$child"
    while kill -0 "$child" 2>/dev/null; do
        wait "$child"
    done
    child=0
    if [ "$stop_requested" -ne 0 ]; then
        break
    fi
    log "Prozess beendet, starte in 3s neu ..."
    sleep 3
done

log "Stopp angefordert, App beendet."
exit 0
