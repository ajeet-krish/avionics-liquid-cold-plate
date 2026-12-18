#!/usr/bin/env python3
"""Export per-body binary STLs for each variant from the locked SolidCraft models."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis" / "work" / "stl"
OUT.mkdir(parents=True, exist_ok=True)
VARIANTS = {
    "v1_serpentine": "variants/coldplate_v1_serpentine.sc",
    "v2_parallel": "variants/coldplate_v2_parallel.sc",
    "v3_pinfin": "variants/coldplate_v3_pinfin.sc",
}
BODIES = ["coldplate_base", "coldplate_lid", "fluid_domain", "oring_seal"]

for tag, sc in VARIANTS.items():
    for body in BODIES:
        out = OUT / f"{body}_{tag}.stl"
        if out.exists() and out.stat().st_size > 1000:
            print("exists", out.name)
            continue
        params = {"path": str(out), "bodies": [body]}
        cmd = ["solidcraft-cli", "exec", "--in", str(ROOT / sc), "file.export", json.dumps(params)]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0 or not out.exists():
            print("FAILED", body, tag, r.stderr[:300], r.stdout[:300])
        else:
            print("wrote", out.name, out.stat().st_size)
