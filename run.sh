#!/usr/bin/env bash
set -euo pipefail

COMMAND="${1:-status}"
shift || true

case "$COMMAND" in
    start)
        echo "Starting autonomous multi-agent engineering team..."
        python3 .mise/scripts/lifecycle/status.py || true
        ;;
    stop)
        echo "Stopping autonomous multi-agent engineering team..."
        ;;
    status)
        echo "Checking team status..."
        python3 .mise/scripts/lifecycle/status.py || true
        ;;
    doctor)
        echo "Running doctor diagnostics..."
        python3 .mise/scripts/lifecycle/doctor.py || true
        ;;
    *)
        echo "Usage: ./run.sh {start|stop|status|doctor}"
        exit 1
        ;;
esac
