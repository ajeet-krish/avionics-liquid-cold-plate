# Avionics Liquid Cold Plate

## Quick Commands

- Rebuild all CAD from scripts: `scripts/rebuild_all.sh`
- Regenerate V2 and V3 core scripts: `python3 scripts/generate_core_scripts.py`
- Check rebuilt metrics only: `python3 scripts/check_build_metrics.py build`
- Re-render screenshots from a saved variant with `solidcraft-cli snapshot` and the visibility scripts in `scripts/screenshots/`
- Build the 3-sheet Rev B drawing package: `python3 scripts/drawings/build_drawings.py --sheet all`
- Validate JSON audit: `python3 -m json.tool audit/verification.json > /dev/null`
- Render the studio portfolio suite: `blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot all`
- Run CFD flow and CHT cases: `analysis/scripts/run_all_cfd.sh` then `analysis/scripts/run_all_cht.sh`
- Post-process flows and build plots/report: `python3 analysis/scripts/process_flow.py`, `python3 analysis/scripts/analyze_and_plot.py`, `python3 analysis/scripts/build_report.py`

## Conventions

- Units are millimeters and degrees. X-Y origin is the footprint center. Z = 0 is the base bottom.
- Variant files contain exactly four bodies: `coldplate_base`, `coldplate_lid`, `oring_seal`, `fluid_domain`.
- Keep the outer envelope, lid, O-ring, lugs, bosses, and holes identical across all three variants.
- Change only the internal core and the resulting `fluid_domain`.
- No separate M4 bolt solids. M4 fastening is represented by the hole pattern.
- Finishing chamfers are 0.6 mm on lid top, base bottom, lug tops, and pad tops only. Keep all Z = 14 seam edges, hole rims, sealing land, and internal fluid edges sharp.
- O-ring is a compressed stadium 1.80 x 1.35 mm, not a circular torus.
- No em dashes, double hyphens, or dash equivalents in prose. Avoid double hyphens in commands where possible.
- 2D drawings are released only after the 3D geometry is audited and locked. The Rev B V3 drawing package is in `drawings/`.

## Project Map

| Path | Purpose |
|---|---|
| `coldplate_master.sc` | Locked empty-cavity master envelope, lid, and O-ring |
| `variants/` | Parametric variant .sc files for serpentine, parallel, and pin-fin cores |
| `scripts/` | Reproducible SolidCraft JSON command scripts, generator, rebuild, and checks |
| `scripts/screenshots/` | Visibility scripts for matched screenshot types |
| `scripts/drawings/build_drawings.py` | Builds and exports the 3-sheet Rev B2 drawing package as `.scdwg`, PDF, 300 DPI PNG, and combined PDF |
| `drawings/` | Released Rev B2 drawings: `CP-101-ASSY_revB2`, `CP-101-001_revB2`, `CP-101-002_revB2` plus combined `coldplate_v3_drawing_package_revB2.pdf` and Rev B archive |
| `exports/<variant>/` | Assembly, fluid-only, and full CHT STEP files plus fine assembly GLB |
| `screenshots/<variant>/` | Four matched 1600 x 1200 PNG views |
| `renders/cold_plate/` | Blender Cycles studio portfolio PNG and WebP set, manifest, and render README |
| `scripts/studio_base.py`, `scripts/render_cold_plate.py` | Reusable studio framework and portfolio render suite |
| `audit/verification.json` | Machine-readable measured values and checks |
| `docs/variant_comparison.md` | Comparison table, mass data, verification evidence, decisions |
| `analysis/` | CFD/FEA cases, scripts, raw results, plots, and temperature fields |
| `docs/cfd_fea_report.md` | CFD and FEA methods, results, plots, and sanity checks |

## Status

| Phase | Description | Status |
|---|---|---|
| 0 | Project scaffold and git initialization | Complete |
| 1 | Master base, lid, and O-ring (Batch 1) | Complete |
| 2 | Master finishing chamfers and lock (Batch 2) | Complete |
| 3 | V1 serpentine core and conformal fluid domain (Batch 3) | Complete |
| 4 | V2 parallel core and conformal fluid domain (Batch 3) | Complete |
| 5 | V3 pin-fin core and conformal fluid domain (Batch 3) | Complete |
| 6 | Verification, STEP exports, matched screenshots, summary, rebuild check | Complete |
| 7 | Rev B geometry update, 3-sheet ASME Y14.5-2018 A3 drawing package, Rev B audit and documentation refresh | Complete |
| 8 | Rev B2 drafting cleanup on all 3 sheets, FOR MFG status, Rev B2 exports, combined revB2 PDF, and README technical report restructure | Complete |
| 9 | CFD flow and CHT sweep in extended AK-Vortex, modal and proof-pressure FEA in extended CrucibleFEA, plots, sanity checks, and report | Complete |

## Deep Docs

- `docs/variant_comparison.md`: full variant comparison. Start here for study data.
- `README.md`: project overview, deliverables, geometry basis, and quick start.
- `audit/verification.json`: body volumes, surface counts, masses, and check status.
- `scripts/rebuild_all.sh`: full scripted rebuild and metric check.
