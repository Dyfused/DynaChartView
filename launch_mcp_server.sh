#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON=python
else
    echo "[ERROR] Python 3.10+ was not found in PATH." >&2
    exit 1
fi

MODE="${1:-}"
HOST="${2:-}"
PORT="${3:-}"

if [[ -z "$MODE" ]]; then
    echo "Select transport mode:"
    echo "  1) stdio (launched by an MCP client)"
    echo "  2) http (Streamable HTTP)"
    echo "  3) sse (legacy HTTP SSE)"
    read -r -p "Mode [1-3] (default 1): " CHOICE
    CHOICE="${CHOICE:-1}"
    case "$CHOICE" in
        1|stdio) MODE=stdio ;;
        2|http) MODE=http ;;
        3|sse) MODE=sse ;;
        *)
            echo "[ERROR] Invalid mode: $CHOICE (expected stdio, http, or sse)." >&2
            exit 1
            ;;
    esac
fi

case "$MODE" in
    stdio|http|sse) ;;
    *)
        echo "[ERROR] Invalid mode: $MODE (expected stdio, http, or sse)." >&2
        exit 1
        ;;
esac

if [[ "$MODE" != "stdio" ]]; then
    if [[ -z "$HOST" ]]; then
        read -r -p "Listen host (default 127.0.0.1): " HOST
        HOST="${HOST:-127.0.0.1}"
    fi
    if [[ -z "$PORT" ]]; then
        read -r -p "Listen port (default 8000): " PORT
        PORT="${PORT:-8000}"
    fi
    while ! [[ "$PORT" =~ ^[0-9]+$ ]] || (( PORT < 1 || PORT > 65535 )); do
        echo "Invalid port, please enter a number between 1 and 65535."
        read -r -p "Listen port (default 8000): " PORT
        PORT="${PORT:-8000}"
    done
fi

echo "Starting DynaChartView MCP Server"
echo "  Transport: $MODE"
if [[ "$MODE" == "http" ]]; then
    echo "  Endpoint:  http://$HOST:$PORT/mcp"
elif [[ "$MODE" == "sse" ]]; then
    echo "  Endpoint:  http://$HOST:$PORT/sse"
fi
echo "Press Ctrl+C to stop."

if [[ "$MODE" == "stdio" ]]; then
    exec "$PYTHON" "$SCRIPT_DIR/dynachartview_mcp_server.py" --transport stdio
else
    exec "$PYTHON" "$SCRIPT_DIR/dynachartview_mcp_server.py" --transport "$MODE" --host "$HOST" --port "$PORT"
fi
