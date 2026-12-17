#!/usr/bin/env bash
# Rebuild the master and all three cold plate variants from the checked-in
# SolidCraft command scripts. Uses the bundled headless SolidCraft CLI so it
# does not touch the interactive design tabs.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:-$ROOT/build}"
mkdir -p "$OUT"

echo "[1/7] Master base solid"
solidcraft-cli run "$ROOT/scripts/build_master_01_base_solid.json" --save "$OUT/master_01.sc" --quiet

echo "[2/7] Master base cuts"
solidcraft-cli run --in "$OUT/master_01.sc" "$ROOT/scripts/build_master_02_base_cuts.json" --save "$OUT/master_02.sc" --quiet

echo "[3/7] Master lid"
solidcraft-cli run --in "$OUT/master_02.sc" "$ROOT/scripts/build_master_03_lid.json" --save "$OUT/master_03.sc" --quiet

echo "[4/7] Master O-ring"
solidcraft-cli run --in "$OUT/master_03.sc" "$ROOT/scripts/build_master_04_oring.json" --save "$OUT/master_04.sc" --quiet

echo "[5/7] Master finishing chamfers"
solidcraft-cli run --in "$OUT/master_04.sc" "$ROOT/scripts/finish_master_05_chamfers.json" --save "$OUT/coldplate_master.sc" --quiet
solidcraft-cli eval --in "$OUT/coldplate_master.sc" --quiet --json-out "$OUT/master_eval.json"

for SPEC in "v1_serpentine:variant_v1_01_core.json" "v2_parallel:variant_v2_01_core.json" "v3_pinfin:variant_v3_01_core.json"; do
  NAME="${SPEC%%:*}"
  CORE="${SPEC#*:}"
  echo "[6/7] Variant $NAME core"
  solidcraft-cli run --in "$OUT/coldplate_master.sc" "$ROOT/scripts/$CORE" --save "$OUT/${NAME}_core.sc" --quiet
  echo "[7/7] Variant $NAME fluid domain"
  solidcraft-cli run --in "$OUT/${NAME}_core.sc" "$ROOT/scripts/build_fluid_domain.json" --save "$OUT/${NAME}.sc" --quiet
  solidcraft-cli eval --in "$OUT/${NAME}.sc" --quiet --json-out "$OUT/${NAME}_eval.json"
done

python3 "$ROOT/scripts/check_build_metrics.py" "$OUT"
