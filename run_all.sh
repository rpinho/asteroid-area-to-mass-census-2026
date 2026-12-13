#!/bin/sh
# Regenerate every result. With --offline, uses only the cached API responses in data/raw/.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
OFF=""
[ "$1" = "--offline" ] && OFF="--offline"
$PY -I src/fetch.py $OFF
$PY -I src/hardware.py $OFF
$PY -I src/controls.py
$PY -I src/census.py $OFF
$PY -I src/c3_yarkovsky.py
$PY -I src/hw_sensitivity.py
$PY -I src/tables.py
