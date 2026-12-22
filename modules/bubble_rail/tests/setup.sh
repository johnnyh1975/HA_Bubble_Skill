#!/bin/sh
# Fetches what the browser tests need into tests/.cache (about 1 GB):
# Home Assistant, Bubble Card and Bubble Card Tools at the tested versions.
set -eu
cd "$(dirname "$0")"
HA=${HA_VERSION:-2026.12.3} CARD=${BUBBLE_CARD_VERSION:-v3.4.3} TOOLS=${BUBBLE_TOOLS_VERSION:-v1.1.1}
mkdir -p .cache
[ -x .cache/venv/bin/hass ] || { uv venv --python 3.14 .cache/venv; uv pip install --python .cache/venv/bin/python "homeassistant==$HA"; }
[ -d .cache/bubble-card ] || git clone -q --depth 1 --branch "$CARD" https://github.com/Clooos/Bubble-Card .cache/bubble-card
[ -d .cache/bubble-card-tools ] || git clone -q --depth 1 --branch "$TOOLS" https://github.com/Clooos/Bubble-Card-Tools .cache/bubble-card-tools
python3 -m pip install -q pytest pyyaml playwright pillow
[ -n "${RAIL_CHROME:-}" ] || python3 -m playwright install ${CI:+--with-deps} "${RAIL_BROWSER:-chromium}"
