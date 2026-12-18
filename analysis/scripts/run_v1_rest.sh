#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/ajeet/Projects/CAD/avionics-liquid-cold-plate"
VORTEX="/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex"
for m in 040 060 080; do
  tag="v1_serpentine_m${m}"
  out="$ROOT/analysis/work/flow/$tag"
  mkdir -p "$out"
  if [ ! -s "$out/snapshot_avg_3d.bin" ]; then
    echo "[flow] $tag"
    "$VORTEX" run "$ROOT/analysis/cases/flow_${tag}.json" --steps 12000 --avg-from 6000 --gpu --out "$out" > "$ROOT/analysis/work/flow/${tag}.log" 2>&1 || echo "FLOW_FAIL $tag"
  fi
done
echo "V1_FLOW_DONE"
