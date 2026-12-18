#!/usr/bin/env bash
# Reproduce the second-pass steady hydraulic sweep.
# Stage 1 runs the 12 baseline cases from a plane-averaged initial guess.
# Stage 2 continues from the stage-1 snapshots to the production settings
# (tolerance 1e-4; final-80-outer pseudo-time average where the flow is in a
# residual limit cycle; 300-iteration runs for V1 0.02 and V2 0.08).
set -euo pipefail
ROOT="/Users/ajeet/Projects/CAD/avionics-liquid-cold-plate"
VORTEX="/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex"
TAGS=(
  v1_serpentine_m020 v1_serpentine_m040 v1_serpentine_m060 v1_serpentine_m080
  v2_parallel_m020 v2_parallel_m040 v2_parallel_m060 v2_parallel_m080
  v3_pinfin_m020 v3_pinfin_m040 v3_pinfin_m060 v3_pinfin_m080
)
for tag in "${TAGS[@]}"; do
  if [ ! -s "$ROOT/analysis/work/steady/$tag/snapshot_avg_3d.bin" ]; then
    echo "[steady] baseline $tag"
    "$VORTEX" steady "$ROOT/analysis/cases/steady_${tag}.json" > "$ROOT/analysis/work/steady/${tag}.log" 2>&1
  fi
done
i=0
for tag in "${TAGS[@]}"; do
  echo "[steady] production $tag"
  "$VORTEX" steady "$ROOT/analysis/cases/steady_prod_${tag}.json" > "$ROOT/analysis/work/steady/prod_${tag}.log" 2>&1 &
  i=$((i+1))
  if [ $((i % 4)) -eq 0 ]; then wait; fi
done
wait
echo "ALL_STEADY_DONE"
