#!/usr/bin/env bash
# Regenerate all matched 1600 x 1200 PNG screenshots for the three variants.
# Section XZ views slice along Y = -35.0 mm through the Rev B inlet bore.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_ROOT="${1:-$ROOT/screenshots}"
SECTION_PLANE="y=-35,flip"
SECTION_CAMERA='{"target":[0,0,9.5],"yaw":0.08,"pitch":0.20,"distance":255}'

for VARIANT in coldplate_v1_serpentine coldplate_v2_parallel coldplate_v3_pinfin; do
  OUT="$OUT_ROOT/$VARIANT"
  DESIGN="$ROOT/variants/$VARIANT.sc"
  mkdir -p "$OUT"

  solidcraft-cli snapshot "$ROOT/scripts/screenshots/show_assembled.json" \
    --in "$DESIGN" \
    --out "$OUT/${VARIANT}_iso_assembled.png" \
    --view iso --no-grid --no-axes --width 1600 --height 1200 --quality fine >/dev/null

  solidcraft-cli snapshot "$ROOT/scripts/screenshots/show_open_top.json" \
    --in "$DESIGN" \
    --out "$OUT/${VARIANT}_open_top_iso.png" \
    --view iso --no-grid --no-axes --width 1600 --height 1200 --quality fine >/dev/null

  solidcraft-cli snapshot "$ROOT/scripts/screenshots/show_fluid_only.json" \
    --in "$DESIGN" \
    --out "$OUT/${VARIANT}_fluid_domain_iso.png" \
    --view iso --no-grid --no-axes --width 1600 --height 1200 --quality fine >/dev/null

  solidcraft-cli snapshot "$ROOT/scripts/screenshots/show_all.json" \
    --in "$DESIGN" \
    --out "$OUT/${VARIANT}_section_xz.png" \
    --camera "$SECTION_CAMERA" \
    --section "$SECTION_PLANE" \
    --no-grid --no-axes --width 1600 --height 1200 --quality fine >/dev/null
done
