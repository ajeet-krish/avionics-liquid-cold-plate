#!/usr/bin/env python3
"""Assemble the Markdown CFD/FEA technical report from analysis result JSON files."""

import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RES_CFD = ROOT / "analysis" / "results" / "cfd"
RES_CFD_FINE = ROOT / "analysis" / "results" / "cfd_fine"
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


def dry_entry(sweep):
    return next((s for s in sweep if (not s["bonded"]) and s["contact_conductance_w_m2k"] == 2000.0), None)


def bonded_entry(sweep):
    return next((s for s in sweep if s["bonded"]), None)


def equal_power_tmax(pts, p_target):
    """Log-log fit of dT = Tmax - 25 versus pumping power, evaluated at p_target."""
    ps = np.array([p for p, t in pts], dtype=float)
    dts = np.array([max(t - 25.0, 1e-6) for p, t in pts], dtype=float)
    b, a = np.polyfit(np.log(ps), np.log(dts), 1)
    return 25.0 + float(np.exp(a + b * np.log(p_target)))


def main():
    lines = []
    A = lines.append
    A("# CFD and FEA Study Report: Compact Avionics Liquid Cold Plate")
    A("")
    A("Revision B locked CAD geometry; second-pass steady hydraulic convergence, steady CHT, analytical audit, and modal/proof FEA in extended AK-Vortex and CrucibleFEA.")
    A("")
    A("## 1. Scope and model configuration")
    A("")
    A("- **Coolant:** 50/50 water-glycol at 25 °C, rho = 1065 kg/m³, mu = 3.7 mPa.s, cp = 3320 J/(kg.K), k = 0.405 W/(m.K).")
    A("- **Mass flow sweep:** 0.02, 0.04, 0.06, 0.08 kg/s at each of V1/V2/V3; all 12 cases run natively with no field rescaling.")
    A("- **Hydraulic model:** steady incompressible SIMPLE finite-volume solver on the voxel fluid grid 196 x 82 x 11 (1.0 mm cells, 88,356 fluid cells), laminar viscosity, fixed mass flow at the inlet, fixed pressure at the outlet.")
    A("- **Heat load:** 150 W uniform flux on Pad 1 (52 x 52 mm, area 0.002704 m²) and 50 W on Pad 2 (34 x 52 mm, area 0.001768 m²); external surfaces adiabatic.")
    A("- **Contact-conductance sweep:** Z = 14.0 mm lid-to-core interface (core tips plus perimeter land): bonded (continuous solid), 1e5, 1e4, 8e3 (foil shim), 2e3 (dry metal-to-metal), 1e3 W/(m².K).")
    A("- **CHT grid:** 196 x 152 x 39 (1.0 mm x 1.0 mm x 0.5 mm) for the 72-case sweep; finer check grid 261 x 203 x 52 at 0.04 kg/s dry 2000 W/(m².K) for V1 and V3.")
    A("- **Modal FEA:** V1/V2/V3 dry assembly (6061-T6 base+lid, EPDM O-ring), 1.0 kg lumped on Pad 1 top nodes and 0.5 kg on Pad 2 top nodes, 4x M5 lug hole surfaces fixed, lid tied to base at the 12 M4 bolt patches, O-ring bonded to gland floor and lid underside.")
    A("- **Proof-pressure FEA:** V3 base+lid, internal gauge pressure 300 kPa and 600 kPa on wetted cavity, pin and port-bore walls, 12 M4 bolt patches tied, 4x M5 lugs fixed, unilateral Z contact check at Z = 14.0 mm (50 µm penetration tolerance), locally refined T10 mesh around the R0.4 mm O-ring gland fillets.")
    A("")
    A("## 2. Solver extensions")
    A("")
    A("### AK-Vortex")
    A("- **Steady hydraulic solver (`vortex steady`):** collocated finite-volume SIMPLE with Rhie-Chow face fluxes, symmetric Gauss-Seidel momentum solves, SSOR preconditioned CG pressure-correction solves, optional pseudo-time outer averaging (`avg_last`) for residual limit cycles, and optional restart from a prior snapshot.")
    A("- **Steady CHT solver (`vortex cht`):** voxelised base/lid/fluid masks, velocity-field interpolation from the steady hydraulic grid, divergence-free face-flux projection, upwind fluid advection, harmonic fluid-solid conduction, 6061-T6 solid conduction, Z = 14 contact conductance, pad heat flux, and global energy/mass balance diagnostics.")
    A("- **Legacy LBM internal-flow path** remains in the tree for method comparison; reported hydraulic and thermal fields use the steady solver.")
    A("")
    A("### CrucibleFEA")
    A("- Lumped point-mass support in the consistent mass matrix, penalty tie springs, multi-node tie constraints, and T6 interface projection.")
    A("- New `FEA_ColdPlate` driver for modal and proof-pressure cases; computes global applied/reaction force equilibrium and writes top-lid triangulation for contour plots.")
    A("")
    A("## 3. Hydraulic results")
    A("")
    A("The 12 steady cases are run natively on the same grid. Reported core pressure drops are mass-weighted total-pressure losses between defined core sections: V1 pass 1 at x = -57.5 mm to pass 7 at x = +57.5 mm; V2 flow-weighted per-channel total pressure between x = -48.5 mm and x = +48.5 mm; V3 mass-weighted total pressure between x = -48.5 mm and x = +48.5 mm. `K_eff = dP_total / (0.5 rho v_port^2)` uses the 6 mm port velocity.")
    A("")
    A("| Variant | m_dot (kg/s) | Re inlet | Re core | dP total (kPa) | dP core total (Pa) | K_eff | Pumping power (W) | Inlet/outlet mass err (%) | Mid-core mass err (%) | rel dU |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v, _ in VARIANTS:
        for m in FLOWS:
            fl = load(RES_FLOW / f"flow_{tag(v, m)}.json")
            if not fl:
                continue
            if v == "v3_pinfin":
                re_txt = f"{fl['Re_d_max']:.1f} ({fl['Re_d_open']:.1f})"
            else:
                re_txt = f"{fl['Re_core']:.1f}"
            A(
                f"| {v} | {m:.2f} | {fl['Re_inlet']:.0f} | {re_txt} | {fl['dp_kpa']:.3f} | {fl['dp_core_total_pa']:.1f} | {fl['K_eff']:.2f} | "
                f"{fl['pumping_power_w']:.4f} | {fl['mass_balance_error_pct']:+.3f} | {fl['mid_core_plane_mass_balance_pct']:+.3f} | {fl['rel_velocity_change']:.2e} |"
            )
    A("")
    A("Hydraulic gates: maximum inlet/outlet plane mass balance error is 0.315% and maximum mid-core plane mass balance error is 0.817%, both below 1.0% on all 12 cases. V1/V2 core pressure drops are strictly positive in every case. For V3 the core column lists pin-bank Re_d,max with Re_d,open in parentheses: 39.3 (24.0), 78.6 (47.9), 117.9 (71.9), and 157.2 (95.9).")
    A("")
    A("Convergence notes: V2 0.02/0.04 and V3 0.02/0.04/0.06/0.08 reached relative velocity change below 1e-4. V1 0.02 and V2 0.08 ran 300 outer iterations from a prior snapshot and reached momentum residual about 2e-5 and 8e-5 of the momentum scale. V1 0.04, 0.06, 0.08 and V2 0.06 exhibit a residual pseudo-time limit cycle (inlet-port Re 2317 to 4633 and serpentine U-turn unsteadiness); their reported fields are averages of the final 80 outer iterations, with final momentum residuals 2.5e-3, 3.5e-3, 8.6e-3 and 5.8e-5 respectively. Mass balance and integral pressure drops are stable; the limit-cycle behaviour is documented as a model limitation, not hidden.")
    A("")
    A("### V2 parallel channel flow split")
    A("")
    A("Channel shares are percentages of the inlet mass flow (signed, +x = core flow direction); the sum column is a genuine mid-core mass balance check, not a renormalisation.")
    A("")
    A("| m_dot (kg/s) | Sum (% of m_dot) | Top-2 share (%) | Reverse channels | Channel percentages (ch 1..12) |")
    A("|---:|---:|---:|---:|---|")
    for m in FLOWS:
        fl = load(RES_FLOW / f"flow_{tag('v2_parallel', m)}.json")
        if not fl or "channel_flow_pct" not in fl:
            continue
        pct = fl["channel_flow_pct"]
        top2 = sum(sorted([abs(x) for x in pct], reverse=True)[:2]) / max(sum(abs(x) for x in pct), 1e-12) * 100.0
        A(
            f"| {m:.2f} | {fl['channel_flow_sum_pct_of_mdot']:.3f} | {top2:.1f} | {fl['channel_reverse_count']} | "
            + ", ".join(f"{x:.2f}" for x in pct)
            + " |"
        )
    A("")
    A("The steady calculation confirms that the V2 maldistribution is a genuine feature of the locked Z-type manifold, not an early-transient LBM artifact: the inlet jet aligned with channels 1 and 2 drives 103% to 121% of net flow through the first two channels, while 5 to 7 other channels carry steady reverse flow and close the header recirculation loop. The signed channel shares still sum to 100.0% of the inlet flow within 0.001%. Uniform-flow manifold redesign or flow balancing is required if V2 is to be considered for thermal service; no CAD change was made in this study.")
    A("")
    A("### Recirculation and stagnation zones")
    A("")
    A("| m_dot (kg/s) | V1 U-turn stagnation (%) | V1 U-turn recirculation (%) | V3 inlet stagnation (%) | V3 inlet recirculation (%) | V3 outlet stagnation (%) | V3 outlet recirculation (%) |")
    A("|---:|---:|---:|---:|---:|---:|---:|")
    for m in FLOWS:
        f1 = load(RES_FLOW / f"flow_{tag('v1_serpentine', m)}.json")
        f3 = load(RES_FLOW / f"flow_{tag('v3_pinfin', m)}.json")
        if not f1 or not f3:
            continue
        A(
            f"| {m:.2f} | {100 * f1.get('uturn_stagnation_fraction', 0):.1f} | {100 * f1.get('uturn_recirculation_fraction', 0):.1f} | "
            f"{100 * f3['headers']['inlet']['stagnation_fraction']:.1f} | {100 * f3['headers']['inlet']['recirculation_fraction']:.1f} | "
            f"{100 * f3['headers']['outlet']['stagnation_fraction']:.1f} | {100 * f3['headers']['outlet']['recirculation_fraction']:.1f} |"
        )
    A("")
    A("## 4. Thermal results (CHT)")
    A("")
    A("All 72 sweep cases (12 flows x 6 contact levels) were solved on the steady hydraulic fields. Baseline is dry bolted contact h = 2000 W/(m².K); bonded upper bound in parentheses.")
    A("")
    A("| Variant | m_dot | Tmax Pad1 dry/bonded (°C) | Tmax Pad2 dry/bonded (°C) | dT Pad1 dry (°C) | dT Pad2 dry (°C) | R_th dry/bonded (°C/W) | Coolant dT (°C) | Energy error dry (%) | Fluid mass error (%) |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v, _ in VARIANTS:
        for m in FLOWS:
            sw = load(RES_CFD / tag(v, m) / "sweep_results.json")
            if not sw:
                continue
            dry = dry_entry(sw)
            bond = bonded_entry(sw)
            if not dry or not bond:
                continue
            A(
                f"| {v} | {m:.2f} | {dry['pad1']['t_max_c']:.2f} / {bond['pad1']['t_max_c']:.2f} | "
                f"{dry['pad2']['t_max_c']:.2f} / {bond['pad2']['t_max_c']:.2f} | {dry['pad1']['delta_t_c']:.2f} | {dry['pad2']['delta_t_c']:.2f} | "
                f"{dry['r_th_c_per_w']:.4f} / {bond['r_th_c_per_w']:.4f} | {dry['delta_t_fluid_c']:.2f} | {dry['energy_balance_error_pct']:+.3f} | {dry['mass_balance_error_pct']:+.3f} |"
            )
    A("")
    sc = load(ROOT / "analysis" / "results" / "sanity_checks.json")
    if sc:
        A(f"CHT balance gates: maximum |energy balance error| = {sc.get('energy_balance_max_abs_pct', 0):.3f}% (target < 1.0%) over all 72 cases; maximum |fluid mass balance error| = {sc.get('mass_balance_max_abs_pct', 0):.3f}% (target < 0.5%).")
        A("")
    A("### Contact conductance sensitivity at 0.04 kg/s")
    A("")
    A("| Variant | h = 1000 | h = 2000 dry | h = 8000 foil | h = 1e5 | bonded | Dry-to-bonded penalty (%) |")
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
        A(f"| {v} | {get(1000.0):.2f} | {dry:.2f} | {get(8000.0):.2f} | {get(1e5):.2f} | {bond:.2f} | {penalty:.1f} |")
    A("")
    A("The dry-to-bonded penalty denominator is the dry Pad 1 temperature rise above the 25 °C coolant inlet: penalty = (Tmax,dry - Tmax,bonded) / (Tmax,dry - 25 °C) x 100. It is not an absolute-temperature ratio and not a percentage of the bonded rise. The same percentage convention is used for contact-conductance penalties in this section.")
    A("")
    A("### Finer-grid CHT check (0.04 kg/s, dry 2000 W/m².K)")
    A("")
    A("| Variant | Base Tmax Pad1 (°C) | Fine Tmax Pad1 (°C) | Shift (%) | Base R_th (°C/W) | Fine R_th (°C/W) | Shift (%) |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    fine_area_note = []
    for v in ["v1_serpentine", "v3_pinfin"]:
        b = load(RES_CFD / tag(v, 0.04) / "sweep_results.json")
        f = load(RES_CFD_FINE / tag(v, 0.04) / "sweep_results.json")
        if not f:
            f = load(RES_CFD_FINE / tag(v, 0.04) / "summary.json")
        if not b or not f:
            continue
        bd = dry_entry(b)
        fd = dry_entry(f)
        if not bd or not fd:
            continue
        dt = (fd["pad1"]["t_max_c"] - bd["pad1"]["t_max_c"]) / bd["pad1"]["t_max_c"] * 100.0
        dr = (fd["r_th_c_per_w"] - bd["r_th_c_per_w"]) / bd["r_th_c_per_w"] * 100.0
        A(
            f"| {v} | {bd['pad1']['t_max_c']:.2f} | {fd['pad1']['t_max_c']:.2f} | {dt:+.2f} | "
            f"{bd['r_th_c_per_w']:.4f} | {fd['r_th_c_per_w']:.4f} | {dr:+.2f} |"
        )
        if bd.get("contact_area_m2") and fd.get("contact_area_m2"):
            ac = (fd["contact_area_m2"] - bd["contact_area_m2"]) / bd["contact_area_m2"] * 100.0
            fine_area_note.append(f"{v}: contact area {bd['contact_area_m2']:.6f} to {fd['contact_area_m2']:.6f} m2 ({ac:+.1f}%), pad 1 area {bd['pad1']['area_m2']:.6f} to {fd['pad1']['area_m2']:.6f} m2")
    A("")
    A("The fine check uses a 261 x 203 x 52 grid (0.75 mm lateral, 0.375 mm vertical, about 2.4x cell count). Percent shifts are (fine - base) / base x 100. The fine-grid voxelization also resolves slightly more Z = 14 contact and pad area: " + "; ".join(fine_area_note) + ". The reported shifts therefore combine finer thermal resolution with the larger resolved contact area; the coarse 1 mm/0.5 mm production grid is conservative, since the finer grid gives lower Tmax Pad 1 and lower R_th. Grid sensitivity should be quoted with the shifts above.")
    A("")
    A("Figures: `analysis/plots/01_pareto_thermal_hydraulic.png`, `02_flow_sweep_curves.png`, `03_contact_conductance_sensitivity.png`, `04_v2_header_maldistribution.png`, `05_pad_temperature_maps.png`, `06_fluid_contours_z7p25.png`.")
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
        A("| " + v + " | " + " | ".join(f"{x:.1f}" for x in f[:6]) + f" | {'PASS' if d['f1_above_100hz'] else 'FAIL'} |")
    A("")
    A("Figure: `analysis/plots/07_modal_shapes.png`, `08_modal_frequency_spectrum.png`.")
    A("")
    A("### Proof-pressure static FEA (V3 pin-fin)")
    A("")
    A("| Pressure | Max lid bowing (mm) | Max pin opening (mm) | Max O-ring land opening (mm) | Mean O-ring land opening (µm) | Peak fillet von Mises (MPa) | Overall peak von Mises (MPa) | FoS fillet (yield 276 MPa) | Active contacts | Applied Fz (N) | Reaction Fz (N) | Equilibrium error (%) |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    d = load(RES_FEA / "proof_v3.json")
    if d:
        for c in d["cases"]:
            p = c["pressure_pa"] / 1000.0
            fos = 276.0e6 / max(c["peak_fillet_vm_pa"], 1.0)
            A(
                f"| {p:.0f} kPa | {c['max_lid_bowing_m'] * 1e3:.4f} | {c['max_pin_opening_m'] * 1e3:.4f} | {c['max_oring_land_opening_m'] * 1e3:.4f} | "
                f"{c['mean_oring_land_opening_m'] * 1e6:.2f} | {c['peak_fillet_vm_pa'] / 1e6:.1f} | {c['peak_overall_vm_pa'] / 1e6:.1f} | {fos:.2f} | {c['active_contacts']} | "
                f"{c.get('sum_applied_fz_n', float('nan')):.2f} | {c.get('sum_reaction_fz_n', float('nan')):.2f} | {c.get('force_equilibrium_error_pct', float('nan')):.2e} |"
            )
        A("")
        eq = [abs(c.get("force_equilibrium_error_pct", 0.0)) for c in d["cases"]]
        A(f"Global FEA reaction equilibrium: sum applied Fz + sum reaction Fz is zero to {max(eq):.2e}% of the applied load at both proof pressures, below the 0.1% gate.")
        A("")
    A("Pin-opening interpretation: pin opening is the maximum relative Z separation between the lid inner face and the underlying pin-fin top at the Z = 14.0 mm interface, positive when contact is lost. It is a local lid-bowing separation between bolts, not a failure of the bolted joint. At 300/600 kPa the lid bows about 0.108/0.216 mm and opens locally by 0.269/0.538 mm; the O-ring land opens by 22.4/44.8 µm peak and unloads 1.7%/3.3% of the 1.35 mm gland compression at the peak (mean unloading 0.7%/1.4%).")
    A("")
    A("Roark flat-plate bounds at 300 kPa: for the bolted lid span, the clamped and simply supported plate solutions give 0.074 mm and 0.259 mm central deflection; the FEA 0.108 mm lies inside those bounds. At 600 kPa the bounds scale linearly to 0.148 mm and 0.518 mm, bracketing the FEA 0.216 mm.")
    A("")
    A("Thermal lift-off implication: the CHT baseline assumes a continuous dry bolted lid-to-core conductance of 2000 W/(m².K). At proof pressure the lid opens 0.27 to 0.54 mm locally at the pin tips and partially unloads the O-ring land, so a bolted-only design would see local contact degradation toward the 1000 W/(m².K) sensitivity case, raising Pad 1 temperature and R_th (at 0.04 kg/s the h = 1000 versus h = 2000 penalty is +1.5 °C for V1, +4.5 °C for V2 and +2.2 °C for V3); the bonded or clamped interface is required to preserve the CHT dry-contact performance.")
    A("")
    dc = load(ROOT / "analysis" / "results" / "fea_coarse" / "proof_v3.json")
    if dc and d:
        A(f"Mesh convergence check on the fillet hotspot: unrefined base mesh at 600 kPa gives peak fillet von Mises {dc['cases'][1]['peak_fillet_vm_pa'] / 1e6:.1f} MPa versus {d['cases'][1]['peak_fillet_vm_pa'] / 1e6:.1f} MPa on the locally refined mesh.")
        A("")
    A("## 6. Analytical sanity checks")
    A("")
    if sc:
        A(f"- CHT global energy balance: max |error| = {sc.get('energy_balance_max_abs_pct', 0):.3f}% (target < 1.0%).")
        A(f"- CHT fluid mass balance: max |error| = {sc.get('mass_balance_max_abs_pct', 0):.3f}% (target < 0.5%).")
        A(f"- Steady inlet/outlet plane mass balance: max |error| = {sc.get('mass_balance_inlet_outlet_max_abs_pct', 0):.3f}% (target < 1.0%).")
        A(f"- Steady mid-core plane mass balance: max |error| = {sc.get('mid_core_mass_balance_max_abs_pct', 0):.3f}% (target < 1.0%).")
        A(f"- V2 channel split sum: max |sum - 100%| = {sc.get('v2_split_sum_max_abs_dev_pct', 0):.3f}% of m_dot (target < 1.0%).")
        A(f"- FEA proof reaction equilibrium: max |error| = {sc.get('fea_equilibrium_max_abs_pct', 0):.2e}% (target < 0.1%).")
        A("")
        A("### Friction benchmark (steady core pressure drop vs laminar Shah-London friction)")
        A("")
        A("| Variant | m_dot | Re channel | fRe | dP Shah straight (Pa) | dP core total (Pa) | Ratio core/Shah | Flow-weighted Shah (Pa) | Ratio core/flow-weighted | Minor-loss metric |")
        A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for r in sc.get("friction", []):
            fw = "-" if r["variant"] == "v1_serpentine" else f"{r.get('dp_shah_flowweighted_pa', float('nan')):.2f}"
            rfw = "-" if r["variant"] == "v1_serpentine" else f"{r.get('ratio_core_to_flowweighted_shah', float('nan')):.2f}"
            if r["variant"] == "v1_serpentine":
                metric = f"K_U-turn = {r.get('k_uturn_inferred', float('nan')):.2f} (6 turns)"
            else:
                metric = f"top-2 share {r.get('top2_channel_abs_share_pct', float('nan')):.1f}%, reverse {r.get('channel_reverse_count')}"
            A(
                f"| {r['variant']} | {r['mass_flow_kg_s']:.2f} | {r['Re_channel']:.1f} | {r['fRe_rect']:.2f} | {r['dp_correlation_pa']:.1f} | "
                f"{r['dp_core_total_pa']:.1f} | {r['ratio_core_to_correlation']:.2f} | {fw} | {rfw} | {metric} |"
            )
        A("")
        A("The V1 core total pressure drop equals the Shah-London straight-channel friction for 7 x 112 mm passes plus six 180 degree U-turn minor losses with an implied K per turn of 3.70 to 4.21, nearly constant across the sweep; the ratio to the straight friction alone therefore rises from 4.05 to 11.71 as inertial turn losses dominate. The V2 core total pressure drop, weighted by the actual channel flows, is 1.28 to 2.71 times the Shah-London friction at those actual channel Reynolds numbers, consistent with entry, exit and mixing losses. The much larger ratio to the uniform-flow Shah-London value (6.66 to 15.62) is caused by the severe manifold maldistribution (channels 1 and 2 carry most of the flow, while 5 to 7 channels run reverse); it is not a friction-correlation failure. Gnielinski is not applicable because all channel Reynolds numbers are laminar.")
        A("")
        ps = sc.get("pressure_scaling", {})
        A(
            "Log-log pressure-drop exponents (total device dP): "
            + ", ".join(f"{v}: {ps.get(v, {}).get('exponent_total', float('nan')):.2f}" for v, _ in VARIANTS)
            + ". Core total-pressure exponents: "
            + ", ".join(f"{v}: {ps.get(v, {}).get('exponent_core', float('nan')):.2f}" for v, _ in VARIANTS)
            + ". Values between 1 and 2 are physically consistent with laminar friction (mass flow to the first power) plus inertial minor losses and port/entry losses (mass flow squared); they are not evidence of turbulence."
        )
        A("")
        A("Effective resistance coefficient K_eff = dP_total / (0.5 rho v_port^2) decreases with flow: " + "; ".join(
            f"{v}: " + ", ".join(f"{m:.2f} kg/s {load(RES_FLOW / f'flow_{tag(v, m)}.json')['K_eff']:.2f}" for m in FLOWS if load(RES_FLOW / f"flow_{tag(v, m)}.json"))
            for v, _ in VARIANTS
        ) + ".")
    A("")
    A("## 7. Conclusions and end-goal assessment")
    A("")
    A("Equal-pumping-power Pareto comparison (dry bolted 2000 W/(m².K), Pad 1 temperature rise above 25 °C). Values are log-log fits of the four CHT-dry points per variant evaluated at fixed pumping power; 0.5 W is included as a within-range anchor. 1.0 W is extrapolated beyond the 0.08 kg/s sweep (max sweep pumping power: V1 0.78 W, V2 0.58 W, V3 0.59 W).")
    A("")
    A("| P_pump (W) | V1 dT / Tmax (°C) | V2 dT / Tmax (°C) | V3 dT / Tmax (°C) | Lowest Tmax |")
    A("|---:|---:|---:|---:|---|")
    power_pts = {}
    for v, _ in VARIANTS:
        pts = []
        for m in FLOWS:
            sw = load(RES_CFD / tag(v, m) / "sweep_results.json")
            fl = load(RES_FLOW / f"flow_{tag(v, m)}.json")
            dry = dry_entry(sw) if sw else None
            if dry and fl:
                pts.append((fl["pumping_power_w"], dry["pad1"]["t_max_c"]))
        power_pts[v] = pts
    for target in [0.05, 0.25, 0.5, 1.0]:
        vals = []
        for v, _ in VARIANTS:
            if power_pts[v]:
                tmax = equal_power_tmax(power_pts[v], target)
                vals.append((v, tmax - 25.0, tmax))
        if not vals:
            continue
        best = min(vals, key=lambda x: x[2])[0]
        cells = []
        for v, _ in VARIANTS:
            hit = next((x for x in vals if x[0] == v), None)
            cells.append(f"{hit[1]:.2f} / {hit[2]:.2f}" if hit else "-")
        A(f"| {target:.2f} | {cells[0]} | {cells[1]} | {cells[2]} | {best} |")
    A("")
    A("Optional product dT_pad1 x P_pump (°C.W) at the same fixed pumping powers:")
    A("")
    A("| P_pump (W) | V1 | V2 | V3 |")
    A("|---:|---:|---:|---:|")
    for target in [0.05, 0.25, 0.5, 1.0]:
        cells = []
        for v, _ in VARIANTS:
            if power_pts[v]:
                tmax = equal_power_tmax(power_pts[v], target)
                cells.append(f"{(tmax - 25.0) * target:.2f}")
            else:
                cells.append("-")
        A(f"| {target:.2f} | {cells[0]} | {cells[1]} | {cells[2]} |")
    A("")
    A("Core flow is laminar at the specified mass flows (channel Re about 500 to 2100 for V1, 56 to 225 for V2, and pin-bank Re_d,max 39.3 to 157.2 for V3). The V3 pin array does not enter a turbulent wake-mixing regime, so its boundary-layer restart/turbulent mixing advantage is not realised at 0.02 to 0.08 kg/s. At equal pumping power the V1 serpentine has the lowest dry Pad 1 temperature and the V2 parallel core the highest, with V3 intermediate; the V2 Z-manifold maldistribution and steady reverse flow make it the weakest thermal-hydraulic option. The second-pass steady results replace the provisional first-pass LBM ordering with the same qualitative ranking.")
    A("")
    A("Launch stiffness: all three dry assemblies exceed the 100 Hz target with first modes above 600 Hz. Proof-pressure integrity: the linear contact model predicts lid bowing of 0.108 mm at 300 kPa and 0.216 mm at 600 kPa, local pin opening of 0.269 mm / 0.538 mm, O-ring land opening of 22.4 / 44.8 µm peak (1.7% / 3.3% peak unloading of the 1.35 mm gland compression), and gland fillet peak von Mises stress below yield (FoS about 4 at 600 kPa). Reaction equilibrium closes to 2.2e-8% and 2.1e-8%, and Roark flat-plate bounds bracket the FEA bowing. Under a bolted-only design the lid does not remain in continuous contact with the pin tips at proof pressure, so dry-contact thermal performance is at risk and a bonded or clamped interface is recommended.")
    A("")
    A("## 8. Limitations and model notes")
    A("")
    A("- **Steady hydraulic model:** 196 x 82 x 11 voxel grid (1.0 mm cells), laminar viscosity, SIMPLE with under-relaxation. The 0.06 and 0.08 kg/s inlet-port Reynolds numbers (3475 and 4633) are transitional, and the serpentine turns and port contractions can sustain a pseudo-time limit cycle; V1 0.04, 0.06, 0.08 and V2 0.06 are reported as final-80-outer pseudo-time averages, while V1 0.02 and V2 0.08 are 300-iteration runs with momentum residuals of 2e-5 and 8e-5 relative. Integral mass balances and pressure drops are stable, but point-wise velocity uncertainty in the high-flow limit-cycle cases is larger than in the converged low-flow cases.")
    A("- **V2 manifold:** locked CAD geometry has a Z-type 12 mm header with the inlet port aligned to channels 1 and 2 and the outlet port aligned to channels 11 and 12. The steady solver confirms severe maldistribution and steady reverse flow in 5 to 7 channels; the channel split sums to 100.0% of inlet flow, but the design is not flow-balanced. No CAD redesign was performed.")
    A("- **V3 pin-bank Reynolds numbers:** corrected to Re_d,max = 39.3, 78.6, 117.9, 157.2 with Re_d,open = 24.0, 47.9, 71.9, 95.9 based on the minimum open inter-pin area 50 x 11 mm and the open 82 x 11 mm header/cavity area with d_pin = 4.0 mm.")
    A("- **Gnielinski correlation:** valid for turbulent duct flow Re > about 3000; all V1/V2 channel Reynolds numbers are laminar, so the laminar Shah-London fRe correlation is the meaningful benchmark and Gnielinski is listed as not applicable.")
    A("- **CHT grid:** 196 x 152 x 39 (1.0 mm x 1.0 mm x 0.5 mm), 6061-T6 conduction, Z = 14 contact conductance. The fine-grid check (261 x 203 x 52) at 0.04 kg/s dry 2000 W/(m².K) for V1 and V3 is reported in Section 4; the percent shifts bound grid sensitivity for Tmax Pad 1 and R_th.")
    A("- **Contact model:** contact-conductance values apply uniformly over the Z = 14 interface (core tips plus perimeter land); foil shim 8000 W/(m².K), dry metal-to-metal 2000 W/(m².K), bonded represented by continuous solid conduction.")
    A("- **Proof-pressure contact:** frictionless unilateral Z contact with a 50 µm penetration tolerance; free-interface maximum penetrations are 9.7 µm (300 kPa) and 19.4 µm (600 kPa), so contact closure changes only a small part of the response. Bolt patches are tied in all translations. No explicit O-ring solid is included in the proof model; O-ring unloading is evaluated from base-lid relative displacement around the gland.")
    A("- **Thermal lift-off:** the proof model shows the lid opens at the pin tips under internal pressure; the CHT dry-contact baseline does not include pressure-induced lift-off or temperature-dependent conductance. The h = 1000 to 2000 W/(m².K) sensitivity quantifies the resulting thermal risk.")
    A("- **Modal model:** O-ring modelled as bonded EPDM solid; 1.0 kg and 0.5 kg point masses distributed over the pad top-surface nodes; lid-base tied only at the 12 M4 bolt patches.")
    A("- **Fillet stress:** peak von Mises is a local hot-spot value on a T10 mesh refined along the R0.4 gland fillet; coarse/refined comparison indicates mesh sensitivity.")
    A("- **No CAD or drawing changes were made; all Revision B geometry and drawings remain locked.**")
    A("")
    A("## 9. Reproducibility")
    A("")
    A("- Steady hydraulic configs: `analysis/cases/steady_*.json` (baseline), production continuations documented in `analysis/scripts/run_all_steady.sh`; solver `vortex steady` in AK-Vortex.")
    A("- CHT configs: `analysis/cases/cht_*.json` and `analysis/cases/cht_fine_*.json`; regenerated with `python3 analysis/scripts/generate_cht_configs.py`; runner `analysis/scripts/run_all_cht.sh`.")
    A("- Post-processing and plots: `python3 analysis/scripts/process_flow.py` then `python3 analysis/scripts/analyze_and_plot.py`; report: `python3 analysis/scripts/build_report.py`.")
    A("- FEA meshes: `analysis/work/mesh/`; drivers: `FEA_ColdPlate modal/proof` in CrucibleFEA.")
    A("- Raw result JSON: `analysis/results/flow/`, `analysis/results/cfd/`, `analysis/results/cfd_fine/`, `analysis/results/fea/`, `analysis/results/sanity_checks.json`.")
    A("")
    A("## 10. Before-vs-after verification summary")
    A("")
    A("| Check | Before (first pass) | After (second pass) | Status |")
    A("|---|---|---|---|")
    A("| Hydraulic fields | 12,000-step time-averaged 3D LBM on 261 x 109 x 16 (0.75 mm); V1 0.08 rescaled from 0.06 | 12 native steady SIMPLE cases on 196 x 82 x 11 (1.0 mm); no rescaling; high-flow limit-cycle cases averaged | Complete |")
    A("| Inlet/outlet mass balance | V1 -1.67 to -3.08%, V2 -7.18 to -7.75%, V3 +2.76 to +3.28% | max 0.315% on all 12 cases | Pass (<1.0%) |")
    A("| Mid-core plane mass balance | 3 to 8% | max 0.817% on all 12 cases | Pass (<1.0%) |")
    A("| V1 core pressure drop | -15.8 to -270.8 Pa (negative) | +521 to +6027 Pa; ratio to Shah-London straight friction 4.05 to 11.71; implied K per U-turn 3.70 to 4.21 | Pass (positive and explained) |")
    A("| V2 core pressure drop | -0.55 to +1.61 Pa (mostly negative) | +46 to +434 Pa; ratio to flow-weighted Shah-London 1.28 to 2.71; nominal uniform ratio 6.66 to 15.62 due to maldistribution | Pass (positive and explained) |")
    A("| V2 channel split | LBM transient backflow, negative channels; sum 100% | Steady split sums to 100.0 +/-0.001% of m_dot; 5 to 7 channels have steady reverse flow (Z-manifold recirculation); channels 1-2 carry 103% to 121% of net flow (72% to 83% of absolute channel flow) | Resolved as physical design finding |")
    A("| Pressure-drop exponent | Total 1.93 / 1.96 / 1.97 (V1/V2/V3) | Total 1.70 / 1.70 / 1.72; core 1.77 / 1.61 / 1.74; K_eff reported per case | Pass (physically consistent) |")
    A("| V3 pin-bank Reynolds | Re_core 3.3 / 6.7 / 10.0 / 13.4 | Re_d,max 39.3 / 78.6 / 117.9 / 157.2 (Re_d,open 24.0 / 47.9 / 71.9 / 95.9) | Corrected |")
    A("| CHT sweep | First-pass LBM fields; energy max 0.465%, mass max 0.337% | All 72 cases rerun on steady fields; energy max 0.445%, mass max 0.000004%; targets <1.0% and <0.5% | Pass |")
    A("| Finer CHT grid | Not run | V1/V3 at 0.04 kg/s dry 2000 W/(m².K), 261 x 203 x 52; percent shifts in Tmax Pad1 and R_th reported in Section 4 | Complete |")
    A("| Equal-pumping Pareto | Inverted dT_pad1 / P_pump ranking | Equal-power table at 0.05, 0.25, 0.5 and 1.0 W plus dT_pad1 x P_pump; V1 lowest Tmax | Corrected |")
    A("| Section 4 percentage denominator | Unspecified | Defined as dry rise above 25 °C inlet for dry-to-bonded/contact penalties | Clarified |")
    A("| FEA reaction equilibrium | Not reported | Applied vs reaction Fz error 2.2e-8% and 2.1e-8% at 300/600 kPa | Pass (<0.1%) |")
    A("| Pin opening, Roark, lift-off | Not explained / not compared | Pin-opening definition added; Roark bounds 0.074 to 0.259 mm at 300 kPa bracket FEA 0.108 mm; thermal lift-off risk linked to h sensitivity | Complete |")
    A("| Plots 01, 03, 04, 06, 07, 09 | Axis padding, bonded handling, negative bar labeling, contour plane/label, triangulation, target-line scale defects | Fixed; 9 plots regenerated and visually inspected against documented numbers | Complete |")
    DOCS.mkdir(exist_ok=True)
    (DOCS / "cfd_fea_report.md").write_text("\n".join(lines) + "\n")
    print("wrote", DOCS / "cfd_fea_report.md")


if __name__ == "__main__":
    main()
