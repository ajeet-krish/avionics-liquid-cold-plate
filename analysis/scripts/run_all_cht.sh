#!/usr/bin/env bash
set -euo pipefail
ROOT="/Users/ajeet/Projects/CAD/avionics-liquid-cold-plate"
VORTEX="/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex"
for variant in v3_pinfin v2_parallel v1_serpentine; do
  for m in 020 040 060 080; do
    tag="${variant}_m${m}"
    snap="$ROOT/analysis/work/flow/$tag/snapshot_avg_3d.bin"
    for i in $(seq 1 300); do
      if [ -s "$snap" ]; then
        sz=$(stat -f%z "$snap" 2>/dev/null || echo 0)
        if [ "$sz" -gt 5000000 ]; then break; fi
      fi
      sleep 5
    done
    echo "[cht] $tag"
    "$VORTEX" cht "$ROOT/analysis/cases/cht_${tag}.json" > "$ROOT/analysis/work/flow/cht_${tag}.log" 2>&1 || echo "CHT_FAIL $tag"
  done
done
echo "ALL_CHT_DONE"
