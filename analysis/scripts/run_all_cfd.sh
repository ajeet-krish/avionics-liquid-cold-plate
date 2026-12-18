#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/ajeet/Projects/CAD/avionics-liquid-cold-plate"
VORTEX="/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex"
mkdir -p "$ROOT/analysis/work/flow" "$ROOT/analysis/results/cfd"
for variant in v3_pinfin v2_parallel v1_serpentine; do
  for m in 020 040 060 080; do
    tag="${variant}_m${m}"
    out="$ROOT/analysis/work/flow/$tag"
    if [ ! -f "$out/snapshot_avg_3d.bin" ]; then
      echo "[flow] $tag"
      "$VORTEX" run "$ROOT/analysis/cases/flow_${tag}.json" --steps 12000 --avg-from 6000 --gpu --out "$out" > "$ROOT/analysis/work/flow/${tag}.log" 2>&1 || echo "FLOW_FAIL $tag"
    fi
  done
done
echo "ALL_FLOW_DONE"
