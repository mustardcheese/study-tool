#!/bin/sh
# Starts the CS 4290 web tutor and opens it in the browser. Ctrl+C stops it.
cd "$(dirname "$0")" || exit 1
(sleep 1; xdg-open http://127.0.0.1:4290 >/dev/null 2>&1) &
exec python3 -B server.py
