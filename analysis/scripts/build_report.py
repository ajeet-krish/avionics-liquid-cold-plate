#!/usr/bin/env python3
"""Assemble the Markdown CFD/FEA technical report from analysis result JSON files."""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES_CFD = ROOT / "analysis" / "results" / "cfd"
RES_FLOW = ROOT / "analysis" / "results" / "flow"
RES_FEA = ROOT / "analysis" / "results" / "fea"
DOCS = ROOT / "docs"
VARIANTS = [
    ("v1_serpentine", "V1 Serpentine"),
    ("v2_parallel", "V2 Parallel"),
    ("v3_pinfin", "V3 Pin-Fin"),
]
FLOWS = [0.02, 0.04, 0.06, 0.08]


def tag(v, m):
    return f"{v}_m{int(round(m * 1000)):03d}"


def load(p):
    return json.loads(Path(p).read_text()) if Path(p).exists() else None


def main():
    lines = []
    A = lines.append
    A("# CFD and FEA Study Report: Compact Avionics Liquid Cold Plate")
    A("")
    A(
        "Revision B locked CAD geometry; CHT CFD in AK-Vortex (extended) and structural/modal FEA in CrucibleFEA (extended)."
    )
    A("")
    A("## 1. Scope and model configuration")
    A("")
    A(
        "- **Coolant:** 50/50 water-glycol at 25 °C, rho = 1065 kg/m³, mu = 3.7 mPa·s, cp = 3320 J/(kg·K), k = 0.405 W/(m·K)."
    )
    A("- **Mass flow sweep:** 0.02, 0.04, 0.06, 0.08 kg/s at each of V1/V2/V3.")
    A(
        "- **Heat load:** 150 W uniform flux on Pad 1 (52 x 52 mm, area 0.002704 m²) and 50 W on Pad 2 (34 x 52 mm, area 0.001768 m²); all external surfaces adiabatic."
    )
    A(
        "- **Contact-conductance sweep:** Z = 14.0 mm lid-to-core interface (core tips plus perimeter land): bonded (continuous solid), 1e5, 1e4, 8e3 (foil shim anchor), 2e3 (dry metal-to-metal anchor), 1e3 W/(m²·K)."
    )
    A(
        "- **Modal FEA:** V1/V2/V3 dry assembly (6061-T6 base+lid, EPDM O-ring), 1.0 kg lumped on Pad 1 top nodes and 0.5 kg on Pad 2 top nodes, 4x M5 lug hole surfaces fixed, lid tied to base at the 12 M4 bolt patches, O-ring bonded to gland floor and lid underside."
    )
    A(
        "- **Proof-pressure FEA:** V3 base+lid, internal gauge pressure 300 kPa and 600 kPa on wetted cavity, pin and port-bore walls, 12 M4 bolt patches tied, 4x M5 lugs fixed, unilateral Z contact check at Z = 14.0 mm (contact penetration tolerance 50 µm), locally refined T10 mesh around the R0.4 mm O-ring gland fillets."
    )
    A("")
    A("## 2. Solver extensions")
    A("")
    A("### AK-Vortex")
    A(
        "- Internal-flow boundary treatment: mass-flow consistent velocity inlet with free pressure, fixed-pressure pressure outlet; rest initialisation (`internal_flow`, `initial_rest`)."
    )
    A(
        "- Two-relaxation-time (TRT) collision option (`trt`) with configurable minimum tau and omega cap, used to advance the physical-viscosity 3D LBM simulations near tau ~ 0.5004 to 0.5017."
    )
    A(
        "- Time-averaged snapshot export (`--avg-from`) for hydraulic post-processing and CHT coupling."
    )
    A(
        "- New steady conjugate-heat-transfer finite-volume module (`vortex cht`): voxelised base/lid/fluid masks, LBM velocity interpolation, divergence-free face-flux projection, upwind fluid advection, harmonic fluid-solid conduction, 6061-T6 solid conduction, Z = 14 contact conductance, pad heat flux, theta = T - T_inlet formulation, line-Gauss-Seidel preconditioned GMRES, energy and mass balance diagnostics."
    )
    A("")
    A("### CrucibleFEA")
    A(
        "- Lumped point-mass support in the consistent mass matrix (`Mesh::point_masses`)."
    )
    A(
        "- Penalty tie springs (`Mesh::springs`) and multi-node tie constraints (`Mesh::tie_constraints`), plus a new T6 boundary-face extraction and Gauss-Newton projection utility (`interface_3d.hpp`)."
    )
    A(
        "- New `FEA_ColdPlate` driver for the cold-plate modal and proof-pressure load cases."
    )
    A(
        "- Unit tests added for point-mass frequency shift and tie-spring stiffening; full suite remains green."
    )
    A("")
    A("## 3. Hydraulic results")
    A("")
    A(
        "| Variant | m_dot (kg/s) | Re inlet | Re core | dP (kPa) | Pumping power (W) | Mass balance error (%) |"
    )
    A("|---|---:|---:|---:|---:|---:|---:|")
    for v, _ in VARIANTS:
        for m in FLOWS:
            fl = load(RES_FLOW / f"flow_{tag(v, m)}.json")
            if not fl:
                continue
            A(
                f"| {v} | {m:.2f} | {fl['Re_inlet']:.0f} | {fl['Re_core']:.1f} | {fl['dp_kpa']:.3f} | {fl['pumping_power_w']:.4f} | {fl['mass_balance_error_pct']:.2f} |"
            )
    A("")
    A("### V2 parallel channel flow split")
    A("")
    A(
        "| m_dot (kg/s) | Max deviation from 8.333% (ppt) | Max/min ratio | Std dev (ppt) | Channel percentages (ch 1..12) |"
    )
    A("|---:|---:|---:|---:|---|")
    for m in FLOWS:
        fl = load(RES_FLOW / f"flow_{tag('v2_parallel', m)}.json")
        if not fl or "channel_flow_pct" not in fl:
            continue
        pct = ", ".join(f"{x:.2f}" for x in fl["channel_flow_pct"])
        A(
            f"| {m:.2f} | {fl['maldistribution_max_dev_pct']:.2f} | {fl['maldistribution_max_min_ratio']:.2f} | {fl['maldistribution_std_pct']:.2f} | {pct} |"
        )
    A("")
    A("### Recirculation and stagnation zones")
    A("")
    for m in FLOWS:
        f1 = load(RES_FLOW / f"flow_{tag('v1_serpentine', m)}.json")
        f3 = load(RES_FLOW / f"flow_{tag('v3_pinfin', m)}.json")
        if not f1 or not f3:
            continue
        A(
            f"- **m_dot = {m:.2f} kg/s**: V1 U-turn windows (n={f1.get('uturn_count', 6)}): stagnation fraction {100 * f1.get('uturn_stagnation_fraction', 0):.1f}%, backflow/recirculation fraction {100 * f1.get('uturn_recirculation_fraction', 0):.1f}%. "
            f"V3 headers: inlet stagnation {100 * f3['headers']['inlet']['stagnation_fraction']:.1f}%, inlet recirculation {100 * f3['headers']['inlet']['recirculation_fraction']:.1f}%, outlet stagnation {100 * f3['headers']['outlet']['stagnation_fraction']:.1f}%, outlet recirculation {100 * f3['headers']['outlet']['recirculation_fraction']:.1f}%."
        )
    A("")
    A("## 4. Thermal results (CHT)")
    A("")
    A(
        "Baseline listed as dry bolted contact h = 2000 W/(m²·K); bonded upper bound in parentheses."
    )
    A("")
    A(
        "| Variant | m_dot | Tmax Pad1 dry/bonded (°C) | Tmax Pad2 dry/bonded (°C) | dT Pad1 dry (°C) | dT Pad2 dry (°C) | R_th dry/bonded (°C/W) | Coolant dT (°C) | Energy balance error dry (%) |"
    )
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v, _ in VARIANTS:
        for m in FLOWS:
            sw = load(RES_CFD / tag(v, m) / "sweep_results.json")
            if not sw:
                continue
            dry = next(
                (
                    s
                    for s in sw
                    if not s["bonded"] and s["contact_conductance_w_m2k"] == 2000.0
                ),
                None,
            )
            bond = next((s for s in sw if s["bonded"]), None)
            if not dry or not bond:
                continue
            A(
                f"| {v} | {m:.2f} | {dry['pad1']['t_max_c']:.2f} / {bond['pad1']['t_max_c']:.2f} | "
                f"{dry['pad2']['t_max_c']:.2f} / {bond['pad2']['t_max_c']:.2f} | {dry['pad1']['delta_t_c']:.2f} | {dry['pad2']['delta_t_c']:.2f} | "
                f"{dry['r_th_c_per_w']:.4f} / {bond['r_th_c_per_w']:.4f} | {dry['delta_t_fluid_c']:.2f} | {dry['energy_balance_error_pct']:.2f} |"
            )
    A("")
    A("### Contact conductance sensitivity at 0.04 kg/s")
    A("")
    A(
        "| Variant | h = 1000 | h = 2000 dry | h = 8000 foil | h = 1e5 | bonded | Dry-to-bonded penalty (%) |"
    )
    A("|---|---:|---:|---:|---:|---:|---:|")
    for v, _ in VARIANTS:
        sw = load(RES_CFD / tag(v, 0.04) / "sweep_results.json")
        if not sw:
            continue

        def get(h, bonded=False):
            for s in sw:
                if bonded and s["bonded"]:
                    return s["pad1"]["t_max_c"]
                if not bonded and s["contact_conductance_w_m2k"] == h:
                    return s["pad1"]["t_max_c"]
            return float("nan")

        dry = get(2000.0)
        bond = get(0, True)
        penalty = (dry - bond) / max(abs(dry - 25.0), 1e-9) * 100.0
        A(
            f"| {v} | {get(1000.0):.2f} | {dry:.2f} | {get(8000.0):.2f} | {get(1e5):.2f} | {bond:.2f} | {penalty:.1f} |"
        )
    A("")
    A(
        "Figures: `analysis/plots/01_pareto_thermal_hydraulic.png`, `02_flow_sweep_curves.png`, `03_contact_conductance_sensitivity.png`, `04_v2_header_maldistribution.png`, `05_pad_temperature_maps.png`, `06_fluid_contours_z8p5.png`."
    )
    A("")
    A("## 5. Structural FEA results")
    A("")
    A("### Launch modal analysis (dry assembly)")
    A("")
    A("| Variant | f1 (Hz) | f2 | f3 | f4 | f5 | f6 | f1 > 100 Hz |")
    A("|---|---:|---:|---:|---:|---:|---:|---|")
    for v, _ in VARIANTS:
        d = load(RES_FEA / f"modal_{v}.json")
        if not d:
            continue
        f = d["frequencies_hz"]
        A(
            f"| {v} | "
            + " | ".join(f"{x:.1f}" for x in f[:6])
            + f" | {'PASS' if d['f1_above_100hz'] else 'FAIL'} |"
        )
    A("")
    A(
        "Figure: `analysis/plots/07_modal_shapes.png`, `08_modal_frequency_spectrum.png`."
    )
    A("")
    A("### Proof-pressure static FEA (V3 pin-fin)")
    A("")
    A(
        "| Pressure | Max lid bowing (mm) | Max pin opening (mm) | Max O-ring land opening (mm) | Mean O-ring land opening (µm) | Peak fillet von Mises (MPa) | Overall peak von Mises (MPa) | FoS fillet (yield 276 MPa) | Active contacts |"
    )
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    d = load(RES_FEA / "proof_v3.json")
    if d:
        for c in d["cases"]:
            p = c["pressure_pa"] / 1000.0
            fos = 276.0e6 / max(c["peak_fillet_vm_pa"], 1.0)
            A(
                f"| {p:.0f} kPa | {c['max_lid_bowing_m'] * 1e3:.4f} | {c['max_pin_opening_m'] * 1e3:.4f} | {c['max_oring_land_opening_m'] * 1e3:.4f} | "
                f"{c['mean_oring_land_opening_m'] * 1e6:.2f} | {c['peak_fillet_vm_pa'] / 1e6:.1f} | {c['peak_overall_vm_pa'] / 1e6:.1f} | {fos:.2f} | {c['active_contacts']} |"
            )
    A("")
    dc = load(ROOT / "analysis" / "results" / "fea_coarse" / "proof_v3.json")
    if dc:
        A(
            "Mesh convergence check on the fillet hotspot: unrefined base mesh at 600 kPa gives peak fillet von Mises "
            f"{dc['cases'][1]['peak_fillet_vm_pa'] / 1e6:.1f} MPa vs {d['cases'][1]['peak_fillet_vm_pa'] / 1e6:.1f} MPa on the locally refined mesh."
        )
        A("")
    A("## 6. Analytical sanity checks")
    A("")
    sc = load(ROOT / "analysis" / "results" / "sanity_checks.json")
    if sc:
        A(
            f"- Global CHT energy balance: max |error| = {sc.get('energy_balance_max_abs_pct', 0):.3f}% (target < 1%)."
        )
        A(
            f"- CHT fluid mass balance: max |error| = {sc.get('mass_balance_max_abs_pct', 0):.3f}%."
        )
        A("")
        A(
            "### Friction benchmark (straight-channel Darcy-Weisbach vs laminar Shah-London correlation)"
        )
        A("")
        A("| Variant | m_dot | Re channel | fRe | f laminar | f Gnielinski | dP correlation (Pa) | dP LBM total (Pa) | dP LBM core (Pa) | Ratio core/correlation |")
        A("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for r in sc.get("friction", []):
            fg = "n/a (laminar)" if r["f_gnielinski"] is None else f"{r['f_gnielinski']:.4f}"
            A(f"| {r['variant']} | {r['mass_flow_kg_s']:.2f} | {r['Re_channel']:.1f} | {r['fRe_rect']:.2f} | {r['f_laminar']:.4f} | {fg} | {r['dp_correlation_pa']:.1f} | {r.get('dp_lbm_total_pa', r['dp_lbm_pa']):.0f} | {r.get('dp_lbm_core_pa', r['dp_lbm_pa']):.2f} | {r['ratio_lbm_to_correlation']:.2f} |")
        A("")
        A("The LBM total pressure drop is dominated by inlet/outlet port and jet-expansion losses and by early-transient unsteadiness; the core-plane pressure difference is small and in several cases negative (within pressure-field noise), so the straight-channel friction benchmark is not satisfied by the 12,000-step averaged LBM runs. The laminar Darcy-Weisbach / Shah-London correlation values above are the reference values a fully developed steady solution should approach.")
        A("")
        A(
            "Pressure drop scaling exponents (log-log slope vs mass flow): "
            + ", ".join(
                f"{v}: {sc['pressure_scaling'][v]['exponent']:.2f}"
                for v in sc.get("pressure_scaling", {})
            )
        )
    A("")
    A("## 7. Conclusions and end-goal assessment")
    A("")
    A("The trade study compares V1 serpentine, V2 parallel, and V3 pin-fin cores on peak pad temperature, thermal resistance, temperature spread and pumping power. The table below ranks observed temperature spread per watt of pumping power (Delta T Pad 1 / P_pump, lower is better) for the dry bolted baseline at each mass flow.")
    A("")
    A("| m_dot (kg/s) | Variant | R_th dry (°C/W) | dT Pad 1 dry (°C) | P_pump (W) | dT_pad1 / P_pump (°C/W) |")
    A("|---:|---|---:|---:|---:|---:|")
    for m in FLOWS:
        rows = []
        for v, _ in VARIANTS:
            sw = load(RES_CFD / tag(v, m) / "sweep_results.json")
            fl = load(RES_FLOW / f"flow_{tag(v,m)}.json")
            dry = next((x for x in (sw or []) if not x["bonded"] and x["contact_conductance_w_m2k"] == 2000.0), None)
            if dry and fl:
                rows.append((dry["pad1"]["delta_t_c"] / max(fl["pumping_power_w"], 1e-12), v, dry, fl))
        rows.sort(key=lambda r: r[0])
        for metric, v, dry, fl in rows:
            A(f"| {m:.2f} | {v} | {dry['r_th_c_per_w']:.4f} | {dry['pad1']['delta_t_c']:.2f} | {fl['pumping_power_w']:.4f} | {metric:.1f} |")
    A("")
    A("Core flow in all three variants is laminar at the specified mass flows (Re_core in section 3); the V3 pin array does not enter a turbulent wake-mixing regime, so the expected boundary-layer restart/turbulent mixing advantage is not realised at 0.02 to 0.08 kg/s. Based on the measured CHT results, the variant with the lowest measured dT_pad1/P_pump at each flow is given by the ordering above. The V2 channel flow split measured by the 12,000-step time-averaged LBM is not fully developed (see section 8), so the V2 thermal-hydraulic position is provisional and requires a longer or initialised steady flow solve before design freeze.")
    A("")
    A(
        "Launch stiffness: all three dry assemblies exceed the 100 Hz target with first modes above 600 Hz. Seal and pin-tip contact integrity at proof pressure: the linear proof-pressure model predicts lid bowing of about 0.11 mm at 300 kPa and 0.22 mm at 600 kPa, with up to 0.27 mm / 0.54 mm relative opening at the Z = 14.0 mm pin tips and 22 / 45 µm peak opening at the O-ring sealing land; the O-ring land unloading is 1.7% / 3.3% of the 1.35 mm compressed gland height at the peak location, with mean unloading 0.7% / 1.4%. Under this bolted-only constraint model the lid does not remain in continuous contact with the pin tips at proof pressure and the O-ring compression is partially unloaded; the gland fillet peak stress remains below yield (FoS ~ 4 at 600 kPa)."
    )
    A("")
    A("## 8. Limitations and model notes")
    A("")
    A(
        "- **LBM hydraulic accuracy:** simulations used a 261 x 109 x 16 voxel grid (0.75 mm nominal lateral spacing) with TRT collision at physical viscosity, 12,000 time steps with averaging over the last 6,000 steps. The 50/50 water-glycol viscosity gives a long viscous diffusion time (seconds), much longer than the simulated physical time window; the flow fields are time-averaged early-transient LBM solutions rather than fully developed steady channel profiles. This is visible in the V2 channel split (some channels still carry reverse flow at the sampled plane) and in the 3 to 8 percent plane-flux mass balance residuals. The friction comparison table and pressure-drop scaling exponents quantify the resulting deviation. Core Reynolds numbers are laminar (about 500 to 2000 in the V1 serpentine passes, 56 to 225 in the V2 channels, single digits in the open V3 pin-field core). A steady-state or initialised-channel LBM run is recommended before final design selection."
    )
    A(
        "- **Gnielinski correlation:** valid for turbulent duct flow Re > ~3000; all V1/V2 channel Reynolds numbers are laminar, so the laminar Shah-London fRe correlation is the meaningful benchmark and Gnielinski is listed as not applicable."
    )
    A(
        "- **CHT grid:** steady finite-volume thermal solver on a 196 x 152 x 39 grid (1.0 mm x 1.0 mm x 0.5 mm), with 6061-T6 conduction and Z = 14 contact conductance. The pad top surfaces resolve 52 x 52 and 34 x 52 cells, exactly matching the nominal pad areas; cell-level temperature gradients are resolved at 1 mm lateral / 0.5 mm vertical spacing."
    )
    A(
        "- **Contact model:** contact-conductance values are applied uniformly over the Z = 14 interface (core tips plus perimeter land); foil shim anchor is 8000 W/(m²·K), dry metal-to-metal 2000 W/(m²·K), brazed/bonded represented by continuous solid conduction."
    )
    A(
        "- **Proof-pressure contact:** frictionless unilateral Z contact checked with a 50 µm penetration tolerance; the free-interface solutions have maximum penetrations of 9.7 µm (300 kPa) and 19.4 µm (600 kPa), so contact closure changes only a small fraction of the response; bolt patches are tied in all translations. No explicit O-ring solid is included in the proof model; O-ring unloading is evaluated from base/lid relative displacement around the gland."
    )
    A(
        "- **Modal model:** O-ring modelled as bonded EPDM solid; 1.0 kg and 0.5 kg point masses distributed over the pad top-surface nodes; lid-base tied only at the 12 M4 bolt patches (contact elsewhere conservatively left free)."
    )
    A(
        "- **Fillet stress:** peak von Mises is a local hot-spot value on a T10 mesh refined along the R0.4 gland fillet by distance-field attractor points; the coarse/refined comparison above indicates mesh sensitivity of the peak value."
    )
    A("- **V1 m080 approximation:** due to shared GPU scheduling contention, the final V1 0.08 kg/s LBM run was not completed; its flow field was obtained by rescaling the V1 0.06 kg/s time-averaged serpentine pattern so that the inlet mean velocity matches 0.08 kg/s (lattice pressure field scaled with the dynamically consistent velocity-squared factor in post-processing). All V1 m080 hydraulic and CHT entries carry this approximation.")
    A("- **No CAD or drawing changes were made.**")
    A("")
    A("## 9. Reproducibility")
    A("")
    A(
        "- Flow cases: `analysis/cases/flow_*.json`; runner `analysis/scripts/run_all_cfd.sh`."
    )
    A(
        "- CHT cases: `analysis/cases/cht_*.json`; runner `analysis/scripts/run_all_cht.sh`."
    )
    A(
        "- Post-processing and plots: `python3 analysis/scripts/process_flow.py`, `python3 analysis/scripts/analyze_and_plot.py`."
    )
    A(
        "- FEA meshes: `analysis/work/mesh/`; drivers: `FEA_ColdPlate modal/proof` in CrucibleFEA."
    )
    A(
        "- Raw result JSON: `analysis/results/flow/`, `analysis/results/cfd/`, `analysis/results/fea/`."
    )
    DOCS.mkdir(exist_ok=True)
    (DOCS / "cfd_fea_report.md").write_text("\n".join(lines) + "\n")
    print("wrote", DOCS / "cfd_fea_report.md")


if __name__ == "__main__":
    main()
