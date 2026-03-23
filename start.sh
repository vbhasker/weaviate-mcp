#!/usr/bin/env bash
# Start both the Upload API and MCP server as separate processes.
# API runs in background on :8001, MCP runs in foreground on stdio.
# Ctrl-C stops both.

set -e

trap 'kill 0' EXIT

uv run python main.py api &
uv run python main.py mcp

wait
