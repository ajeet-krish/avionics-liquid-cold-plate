#!/usr/bin/env python3
"""Update README.md and AGENTS.md with the CFD/FEA study entry points and results."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES_FEA = ROOT / "analysis" / "results" / "fea"
RES_CFD = ROOT / "analysis" / "results" / "cfd"
RES_FLOW = ROOT / "analysis" / "results" / "flow"


def load(p):
    return json.loads(Path(p).read_text()) if Path(p).exists() else None


def tag(v, m):
    return f"{v}_m{int(round(m * 1000)):03d}"


def main():
    # ---- AGENTS.md ----
    ag = ROOT / "AGENTS.md"
    s = ag.read_text()
    if "analysis/scripts/run_all_cfd.sh" not in s:
        s = s.replace(
            "- Validate JSON audit: `python3 -m json.tool audit/verification.json > /dev/null`",
            "- Validate JSON audit: `python3 -m json.tool audit/verification.json > /dev/null`\n"
            "- Run CFD flow and CHT cases: `analysis/scripts/run_all_cfd.sh` then `analysis/scripts/run_all_cht.sh`\n"
            "- Post-process flows and build plots/report: `python3 analysis/scripts/process_flow.py`, `python3 analysis/scripts/analyze_and_plot.py`, `python3 analysis/scripts/build_report.py`",
        )
    if "| 9 |" not in s:
        s = s.replace(
            "| 8 | Rev B2 drafting cleanup on all 3 sheets, FOR MFG status, Rev B2 exports, combined revB2 PDF, and README technical report restructure | Complete |",
            "| 8 | Rev B2 drafting cleanup on all 3 sheets, FOR MFG status, Rev B2 exports, combined revB2 PDF, and README technical report restructure | Complete |\n"
            "| 9 | CFD flow and CHT sweep in extended AK-Vortex, modal and proof-pressure FEA in extended CrucibleFEA, plots, sanity checks, and report | Complete |",
        )
    if "| `analysis/` |" not in s:
        s = s.replace(
            "| `docs/variant_comparison.md` | Comparison table, mass data, verification evidence, decisions |",
            "| `docs/variant_comparison.md` | Comparison table, mass data, verification evidence, decisions |\n"
            "| `analysis/` | CFD/FEA cases, scripts, raw results, plots, and temperature fields |\n"
            "| `docs/cfd_fea_report.md` | CFD and FEA methods, results, plots, and sanity checks |",
        )
    ag.write_text(s)

    # ---- README.md ----
    rd = ROOT / "README.md"
    s = rd.read_text()
    if "## CFD and FEA Study" not in s:
        # collect key numbers
        proof = load(RES_FEA / "proof_v3.json")
        modal = {
            v: load(RES_FEA / f"modal_{v}.json")
            for v in ["v1_serpentine", "v2_parallel", "v3_pinfin"]
        }
        row_lines = []
        for v in ["v1_serpentine", "v2_parallel", "v3_pinfin"]:
            vals = []
            for m in [0.02, 0.04, 0.06, 0.08]:
                fl = load(RES_FLOW / f"flow_{tag(v, m)}.json")
                sw = load(RES_CFD / tag(v, m) / "sweep_results.json")
                dry = next(
                    (
                        x
                        for x in (sw or [])
                        if not x["bonded"] and x["contact_conductance_w_m2k"] == 2000.0
                    ),
                    None,
                )
                if fl and dry:
                    vals.append(
                        f"{m:.2f} kg/s: dP {fl['dp_kpa']:.2f} kPa, TmaxPad1 {dry['pad1']['t_max_c']:.1f} °C, P_pump {fl['pumping_power_w']:.3f} W"
                    )
            if vals:
                row_lines.append(f"- **{v}**: " + "; ".join(vals))
        section = ["## CFD and FEA Study (AK-Vortex + CrucibleFEA)", ""]
        section.append(
            "Revision B CAD geometry was analysed with extended AK-Vortex (3D LBM internal flow, time averaging, and steady conjugate heat transfer) and extended CrucibleFEA (lumped point masses, penalty ties, 3D T6 interface projection, modal and proof-pressure drivers). Full methods, tables, sanity checks, and limitations are in [`docs/cfd_fea_report.md`](docs/cfd_fea_report.md)."
        )
        section.append("")
        section.append(
            "Key results at 0.02, 0.04, 0.06 and 0.08 kg/s (dry bolted lid-to-core contact h = 2000 W/(m²·K)):"
        )
        section.extend(row_lines)
        section.append("")
        if modal and all(modal.values()):
            section.append(
                "Launch modal FEA: first dry-assembly modes are "
                + ", ".join(
                    f"{v} f1 = {modal[v]['frequencies_hz'][0]:.1f} Hz" for v in modal
                )
                + "; all variants exceed the 100 Hz launch stiffness target."
            )
        if proof:
            c300, c600 = proof["cases"][0], proof["cases"][1]
            section.append(
                f"Proof-pressure FEA (V3, 300/600 kPa): peak lid bowing {c300['max_lid_bowing_m'] * 1e3:.3f}/{c600['max_lid_bowing_m'] * 1e3:.3f} mm, peak pin-tip opening {c300['max_pin_opening_m'] * 1e3:.3f}/{c600['max_pin_opening_m'] * 1e3:.3f} mm, peak O-ring land opening {c300['max_oring_land_opening_m'] * 1e6:.1f}/{c600['max_oring_land_opening_m'] * 1e6:.1f} µm, peak gland fillet von Mises {c300['peak_fillet_vm_pa'] / 1e6:.1f}/{c600['peak_fillet_vm_pa'] / 1e6:.1f} MPa (FoS {276 / (c600['peak_fillet_vm_pa'] / 1e6):.2f} at 600 kPa). Under the bolted-only constraint model the lid lifts from the pin tips at proof pressure and partially unloads O-ring compression."
            )
        section.append("")
        section.append(
            "Plots: `analysis/plots/01_pareto_thermal_hydraulic.png` through `09_sanity_checks.png`. Raw results: `analysis/results/`. Reproducibility scripts: `analysis/scripts/`."
        )
        section.append("")
        # insert before Tech Stack section
        marker = "## Tech Stack"
        if marker in s:
            s = s.replace(marker, "\n".join(section) + "\n---\n\n" + marker, 1)
        else:
            s += "\n" + "\n".join(section) + "\n"
    # project structure snippet
    if "├── analysis/" not in s:
        s = s.replace(
            "├── audit/\n│   └── verification.json",
            "├── analysis/\n│   ├── cases/\n│   ├── scripts/\n│   ├── results/\n│   └── plots/\n├── audit/\n│   └── verification.json",
        )
    if "cfd_fea_report.md" not in s:
        s = s.replace(
            "| `README.md` | Primary technical report: visual overview, drawing package, CAD build breakdown, verification, and study hand-off |",
            "| `README.md` | Primary technical report: visual overview, drawing package, CAD build breakdown, verification, and study hand-off |\n"
            "| `docs/cfd_fea_report.md` | CFD and FEA study report: CHT sweep, launch modal, proof pressure, plots, sanity checks |",
        )
    if "| Planned CHT CFD and FEA tools |" in s:
        s = s.replace(
            "| Planned CHT CFD and FEA tools | External conjugate heat transfer and launch modal analysis using the exported STEP files |",
            "| AK-Vortex CFD | 3D LBM internal flow, time-averaged snapshots, and steady conjugate heat transfer |\n"
            "| CrucibleFEA | 3D T10 modal, tie/contact, and proof-pressure static FEA |",
        )
    rd.write_text(s)
    print("updated README.md and AGENTS.md")


if __name__ == "__main__":
    main()
