#!/bin/sh
# Default: open the visualisation in the browser. "./run.sh headless [args]" runs without it.
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q --disable-pip-version-check -r requirements.txt
if [ "$1" = headless ]; then shift; python run.py "$@"; else solara run server.py --open; fi
