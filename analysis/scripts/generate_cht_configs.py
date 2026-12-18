#!/usr/bin/env python3
"""Generate CHT configs for each variant and mass-flow case (with contact sweep)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VARIANTS = ["v1_serpentine", "v2_parallel", "v3_pinfin"]
FLOWS = [0.02, 0.04, 0.06, 0.08]
SWEEP = ["bonded", "100000", "10000", "8000", "2000", "1000"]

for variant in VARIANTS:
    for mdot in FLOWS:
        tag = f"{variant}_m{int(round(mdot*1000)):03d}"
        snap = ROOT / "analysis" / "work" / "flow" / tag / "snapshot_avg_3d.bin"
        cfg = {
            "id": f"cht_{tag}",
            "grid": {"nx": 196, "ny": 152, "nz": 39, "lx": 0.196, "ly": 0.152, "lz": 0.0195},
            "stl": {
                "base": str(ROOT / "analysis/work/stl" / f"coldplate_base_{variant}.stl"),
                "lid": str(ROOT / "analysis/work/stl" / f"coldplate_lid_{variant}.stl"),
                "fluid": str(ROOT / "analysis/work/stl" / f"fluid_domain_{variant}.stl"),
            },
            "transform": {"scale": 0.001, "offset": [0.098, 0.076, 0.0]},
            "flow": {
                "snapshot": str(snap),
                "lbm_nx": 196, "lbm_ny": 82, "lbm_nz": 11,
                "lbm_origin_m": [-0.098, -0.041, 0.003],
                "lbm_spacing_m": 0.001, "lbm_spacing_xyz": [0.001, 0.001, 0.001],
                "mass_flow_kg_s": mdot,
                "rho": 1065.0, "cp": 3320.0, "mu": 0.0037, "k_fluid": 0.405,
            },
            "solid": {"k_base": 167.0, "k_lid": 167.0},
            "thermal": {
                "t_inlet_c": 25.0,
                "pad1": {"x0": -0.052, "x1": 0.0, "y0": -0.026, "y1": 0.026, "power_w": 150.0},
                "pad2": {"x0": 0.017, "x1": 0.051, "y0": -0.026, "y1": 0.026, "power_w": 50.0},
                "contact_sweep": SWEEP,
            },
            "output": {
                "out_dir": str(ROOT / "analysis" / "results" / "cfd" / tag),
                "save_field": True,
                "tag": tag,
            },
        }
        out = ROOT / "analysis" / "cases" / f"cht_{tag}.json"
        out.write_text(json.dumps(cfg, indent=2) + "\n")

# Finer-grid CHT check at 0.04 kg/s dry contact 2000 W/(m2 K) for V1 and V3
for variant in ["v1_serpentine", "v3_pinfin"]:
    mdot = 0.04
    tag = f"{variant}_m{int(round(mdot*1000)):03d}"
    snap = ROOT / "analysis" / "work" / "flow" / tag / "snapshot_avg_3d.bin"
    cfg = {
        "id": f"cht_fine_{tag}",
        "grid": {"nx": 261, "ny": 203, "nz": 52, "lx": 0.196, "ly": 0.152, "lz": 0.0195},
        "stl": {
            "base": str(ROOT / "analysis/work/stl" / f"coldplate_base_{variant}.stl"),
            "lid": str(ROOT / "analysis/work/stl" / f"coldplate_lid_{variant}.stl"),
            "fluid": str(ROOT / "analysis/work/stl" / f"fluid_domain_{variant}.stl"),
        },
        "transform": {"scale": 0.001, "offset": [0.098, 0.076, 0.0]},
        "flow": {
            "snapshot": str(snap),
            "lbm_nx": 196, "lbm_ny": 82, "lbm_nz": 11,
            "lbm_origin_m": [-0.098, -0.041, 0.003],
            "lbm_spacing_m": 0.001, "lbm_spacing_xyz": [0.001, 0.001, 0.001],
            "mass_flow_kg_s": mdot,
            "rho": 1065.0, "cp": 3320.0, "mu": 0.0037, "k_fluid": 0.405,
        },
        "solid": {"k_base": 167.0, "k_lid": 167.0},
        "thermal": {
            "t_inlet_c": 25.0,
            "pad1": {"x0": -0.052, "x1": 0.0, "y0": -0.026, "y1": 0.026, "power_w": 150.0},
            "pad2": {"x0": 0.017, "x1": 0.051, "y0": -0.026, "y1": 0.026, "power_w": 50.0},
            "contact_sweep": ["2000"],
        },
        "output": {
            "out_dir": str(ROOT / "analysis" / "results" / "cfd_fine" / tag),
            "save_field": False,
            "tag": tag,
        },
    }
    out = ROOT / "analysis" / "cases" / f"cht_fine_{tag}.json"
    out.write_text(json.dumps(cfg, indent=2) + "\n")
print("wrote 12 CHT configs and 2 fine-grid CHT configs")
