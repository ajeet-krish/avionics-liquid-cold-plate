# Compact Spacecraft Avionics Liquid Cold Plate

A parametric, four-body liquid cold plate assembly modeled in SolidCraft for spacecraft avionics and humanoid compute thermal management. The plate uses an opposite-corner Z-flow architecture with an O-ring sealed lid, raised electronics thermal pads, Y-edge mounting lugs, and three interchangeable internal cores for coupled Conjugate Heat Transfer (CHT) CFD, launch modal FEA, and proof-pressure FEA comparison. Revision B locks the 3D geometry; Revision B2 is the released drafting cleanup of the three-sheet ASME Y14.5-2018 A3 drawing package. This README is the project engineering report and includes second-pass steady hydraulic results, steady CHT results, structural FEA results, verification evidence, design implications, and standards traceability.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-Parametric_CAD-2F6F8F?style=flat-square" />
  <img src="https://img.shields.io/badge/ASME_Y14.5-2018-1F883D?style=flat-square" />
  <img src="https://img.shields.io/badge/ISO_2768-mK_General_Tolerances-8250DF?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-3_Exports-555555?style=flat-square" />
  <img src="https://img.shields.io/badge/CHT_CFD-Steady_Second_Pass-18A6B8?style=flat-square" />
  <img src="https://img.shields.io/badge/Modal_FEA-Study_Ready-6C757D?style=flat-square" />
</p>

**Document status:** Revision B geometry (locked), Rev B2 drawings (FOR MFG), analysis pass 2 (steady hydraulics, CHT, modal and proof-pressure FEA). **Model credibility status:** solution-verified with analytic, conservation, equilibrium, and mesh-sensitivity checks; not test-validated because no experimental data exist in the project. All hydraulic, thermal, and structural performance values in this README are from the second-pass steady solver and the updated FEA; the first-pass LBM transient values are superseded.

| Document control | Value |
|---|---|
| Document | Engineering technical report and project README |
| Geometry | Revision B, locked |
| Drawings | Rev B2, 3-sheet ASME Y14.5-2018 A3 package, status FOR MFG |
| Analysis baseline | Second pass: 12 steady hydraulic cases, 72 CHT cases, modal and proof-pressure FEA |
| Validation status | Solution-verified; not test-validated |
| Primary evidence | `docs/cfd_fea_report.md`, `audit/verification.json`, `analysis/results/` |
| Revision history | First pass: LBM/CHT/FEA study. Second pass: steady hydraulic convergence, steady CHT, fine-grid check, FEA reaction equilibrium, standards-informed report and plot refresh. |

---

## Visual Overview

### Studio Portfolio Renders

<p align="center">
  <a href="renders/cold_plate/01_hero_assembled_16x9.png"><img src="renders/cold_plate/01_hero_assembled_16x9.webp" alt="Studio hero render of the assembled pin-fin cold plate" width="100%"/></a>
  <br/>
  <em>Studio hero render of the assembled pin-fin cold plate with satin 7075 aluminum base, dark anodized lid, anodized fittings, and M4 socket-head hardware. Click for the 2560 x 1440 PNG. Alternate hero crops: <a href="renders/cold_plate/01_hero_assembled.png">4:3</a> and <a href="renders/cold_plate/01_hero_assembled_1x1.png">1:1</a>.</em>
</p>

<table>
  <tr>
    <td width="50%" align="center">
      <a href="renders/cold_plate/02_clear_lid_pinfin.png"><img src="renders/cold_plate/02_clear_lid_pinfin.webp" alt="Clear acrylic lid reveal of the pin-fin array and sapphire coolant gradient" width="100%"/></a>
      <br/>
      <em>Clear-lid pin-fin reveal with sapphire coolant gradient</em>
    </td>
    <td width="50%" align="center">
      <a href="renders/cold_plate/04_exploded_pinfin.png"><img src="renders/cold_plate/04_exploded_pinfin.webp" alt="Exploded pin-fin cold plate assembly with crimson O-ring, coolant slug, and fittings" width="100%"/></a>
      <br/>
      <em>Exploded pin-fin stack: base, coolant volume, crimson O-ring, lid, fittings, and bolts</em>
    </td>
  </tr>
</table>

<p align="center">
  <a href="renders/cold_plate/03_three_variants_open.png"><img src="renders/cold_plate/03_three_variants_open.webp" alt="Serpentine, parallel, and pin-fin open baseplates side by side" width="100%"/></a>
  <br/>
  <em>Open baseplate comparison, left to right: V1 serpentine, V2 parallel, and V3 pin-fin cores in shared orientation</em>
</p>

<table>
  <tr>
    <td width="33%" align="center">
      <a href="renders/cold_plate/05_parts/part_pinfin_macro.png"><img src="renders/cold_plate/05_parts/part_pinfin_macro.webp" alt="Macro render of the pin-fin array and inlet plenum" width="100%"/></a>
      <br/>
      <em>V3 pin-fin macro: 98 staggered pins and inlet plenum</em>
    </td>
    <td width="33%" align="center">
      <a href="renders/cold_plate/05_parts/part_serpentine_base.png"><img src="renders/cold_plate/05_parts/part_serpentine_base.webp" alt="Isolated serpentine baseplate and seal groove" width="100%"/></a>
      <br/>
      <em>V1 serpentine baseplate and seal groove</em>
    </td>
    <td width="33%" align="center">
      <a href="renders/cold_plate/05_parts/part_parallel_base.png"><img src="renders/cold_plate/05_parts/part_parallel_base.webp" alt="Isolated parallel manifold baseplate" width="100%"/></a>
      <br/>
      <em>V2 parallel manifold baseplate</em>
    </td>
  </tr>
</table>

<p align="center"><em>Headless Blender Cycles studio suite in <code>renders/cold_plate/</code>. Every WebP links to its full-resolution PNG; see <a href="renders/cold_plate/README.md">renders/cold_plate/README.md</a> for materials, cameras, and render settings.</em></p>

### Assembled Assembly

<p align="center">
  <img src="screenshots/coldplate_v1_serpentine/coldplate_v1_serpentine_iso_assembled.png" alt="Assembled avionics liquid cold plate with raised thermal pads, mounting lugs, port bosses, and M4 hole pattern" width="100%"/>
  <br/>
  <em>Assembled cold plate: 160 x 120 mm envelope, dual thermal pads, four Y-edge lugs, and opposite-corner Z-flow ports. The three `iso_assembled` screenshots are byte-identical across variants.</em>
</p>

### Internal Core Comparison

<table>
  <tr>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v1_serpentine/coldplate_v1_serpentine_open_top_iso.png" alt="V1 serpentine core with lid removed" width="100%"/>
      <br/>
      <em>V1 Serpentine: 7 passes, 6 baffles</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v2_parallel/coldplate_v2_parallel_open_top_iso.png" alt="V2 parallel channel core with lid removed" width="100%"/>
      <br/>
      <em>V2 Parallel: 12 channels, 11 fins</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v3_pinfin/coldplate_v3_pinfin_open_top_iso.png" alt="V3 pin-fin core with lid removed" width="100%"/>
      <br/>
      <em>V3 Pin-Fin: 98 staggered pins, 11 mm headers</em>
    </td>
  </tr>
</table>

### Fluid Domains

<table>
  <tr>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v1_serpentine/coldplate_v1_serpentine_fluid_domain_iso.png" alt="V1 serpentine fluid domain" width="100%"/>
      <br/>
      <em>V1 Serpentine Fluid Domain</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v2_parallel/coldplate_v2_parallel_fluid_domain_iso.png" alt="V2 parallel fluid domain" width="100%"/>
      <br/>
      <em>V2 Parallel Fluid Domain</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v3_pinfin/coldplate_v3_pinfin_fluid_domain_iso.png" alt="V3 pin-fin fluid domain" width="100%"/>
      <br/>
      <em>V3 Pin-Fin Fluid Domain</em>
    </td>
  </tr>
</table>

<p align="center"><em>Isolated coolant volumes: inlet and outlet stalks, core cutouts, and no O-ring leakage volume</em></p>

### Section Views at Y = -35 mm

<table>
  <tr>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v1_serpentine/coldplate_v1_serpentine_section_xz.png" alt="V1 serpentine XZ section through inlet bore" width="100%"/>
      <br/>
      <em>V1 Serpentine Section</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v2_parallel/coldplate_v2_parallel_section_xz.png" alt="V2 parallel XZ section through inlet bore" width="100%"/>
      <br/>
      <em>V2 Parallel Section</em>
    </td>
    <td width="33%" align="center">
      <img src="screenshots/coldplate_v3_pinfin/coldplate_v3_pinfin_section_xz.png" alt="V3 pin-fin XZ section through inlet bore" width="100%"/>
      <br/>
      <em>V3 Pin-Fin Section</em>
    </td>
  </tr>
</table>

<p align="center"><em>Shared inlet bore, O-ring gland cross-sections, the Z = 14.0 mating plane, and variant-dependent core sections</em></p>

### Drawing Package Previews

<table>
  <tr>
    <td width="50%" align="center">
      <img src="drawings/CP-101-ASSY_revB2.png" alt="Sheet 1 CP-101-ASSY Rev B2 assembly drawing" width="100%"/>
      <br/>
      <em>Sheet 1, CP-101-ASSY: assembly, Section A-A, and BOM</em>
    </td>
    <td width="50%" align="center">
      <img src="drawings/CP-101-001_revB2.png" alt="Sheet 2 CP-101-001 Rev B2 coldplate base drawing" width="100%"/>
      <br/>
      <em>Sheet 2, CP-101-001: coldplate base, Section B-B, and Detail C</em>
    </td>
  </tr>
</table>

<p align="center">
  <img src="drawings/CP-101-002_revB2.png" alt="Sheet 3 CP-101-002 Rev B2 coldplate lid drawing" width="100%"/>
  <br/>
  <em>Sheet 3, CP-101-002: coldplate lid, Section D-D, and pad GD&T</em>
</p>

<p align="center"><em>Rev B2 ASME Y14.5-2018 A3 drawing package. Document status FOR MFG; revision Rev B2; combined vector PDF at <code>drawings/coldplate_v3_drawing_package_revB2.pdf</code>.</em></p>

### CFD and FEA Analysis Highlights

<table>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/plots/01_pareto_thermal_hydraulic.png" alt="Thermal-hydraulic Pareto of peak Pad 1 temperature versus pressure drop" width="100%"/>
      <br/>
      <em>Thermal-hydraulic Pareto at 0.02 to 0.08 kg/s: V1 leads on temperature at equal pumping power; V2 is worst because of the locked Z-manifold maldistribution.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/plots/05_pad_temperature_maps.png" alt="Top-face pad temperature maps at 0.04 kg/s and dry 2000 W/m2K contact" width="100%"/>
      <br/>
      <em>Pad temperature maps at 0.04 kg/s, dry bolted contact 2000 W/(m².K): V1 47.75 °C, V3 52.79 °C, V2 61.56 °C on Pad 1.</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/plots/06_fluid_contours_z7p25.png" alt="Port-centerline velocity and gauge pressure contours at 0.04 kg/s" width="100%"/>
      <br/>
      <em>Port-centerline coolant contours at Z = 7.25 mm, 0.04 kg/s: V1 serpentine pressure drop 3.07 kPa; V2 2.28 kPa with strong header maldistribution; V3 2.29 kPa.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/plots/07_modal_shapes.png" alt="Top-lid modal deflection shapes for modes 1, 2, and 3" width="100%"/>
      <br/>
      <em>Dry assembly lid mode shapes; first modes are 603.3 Hz (V1), 606.3 Hz (V2), and 601.4 Hz (V3), above the 100 Hz launch stiffness target.</em>
    </td>
  </tr>
</table>

---

## Contents

1. [Project Summary](#project-summary)
2. [Product Breakdown](#product-breakdown)
3. [Configuration, Drawings, and Manufacturing](#configuration-drawings-and-manufacturing)
4. [Analysis Requirements and Verification Basis](#analysis-requirements-and-verification-basis)
5. [CFD and CHT Analysis](#cfd-and-cht-analysis)
6. [Structural FEA](#structural-fea)
7. [Analysis Verification and Quality Gates](#analysis-verification-and-quality-gates)
8. [Design Implications and Real-World Usage](#design-implications-and-real-world-usage)
9. [Limitations and Risks](#limitations-and-risks)
10. [Standards Traceability](#standards-traceability)
11. [References](#references)
12. [Reproducibility and Project Structure](#reproducibility-and-project-structure)
13. [Documentation](#documentation)
14. [Appendices](#appendices)

---

## Project Summary

This project is a compact liquid cold plate for high-power spacecraft avionics or humanoid compute modules. A 150 W primary FPGA or compute zone and a 50 W secondary power converter zone mount to two raised pads on the lid. Heat spreads through the 6061-T6 aluminum lid into a sealed coolant cavity in the base, where internal baffles, fins, or pins increase wetted area and control the flow path. The coolant is 50/50 water-glycol at 25 °C inlet, with mass flow swept from 0.02 to 0.08 kg/s in three internal-core variants.

The plate is fully parametric. The 31 specified driving dimensions plus derived helpers are named parameters in SolidCraft, and the checked-in command scripts rebuild the master and all three variants. Each variant contains exactly four solid bodies: `coldplate_base`, `coldplate_lid`, `oring_seal`, and a conformal `fluid_domain`. The Revision B geometry is locked. Revision B2 is the released drafting cleanup of the three-sheet ASME Y14.5-2018 A3 drawing package for the V3 pin-fin assembly, base, and lid; the 3D CAD geometry is unchanged between Rev B and Rev B2.

### Decision Summary

| Decision item | Result | Design effect |
|---|---|---|
| Preferred internal core | V1 serpentine at equal pumping power from 0.05 to 1.0 W (1.0 W extrapolated) | Lowest dry Pad 1 temperature at fixed pump power; higher pressure drop than V2/V3 at the same mass flow |
| V2 parallel core | Locked Z-type manifold produces steady reverse flow in 5 to 7 of 12 channels | Do not select V2 for thermal service without manifold redesign or flow balancing |
| V3 pin-fin core | Intermediate thermal performance; pin-bank Re_d,max 39.3 to 157.2 (laminar) | Viable second choice; proof-pressure pin opening degrades dry contact unless bonded or clamped |
| Thermal interface | Dry-to-bonded Pad 1 temperature penalty is 33.4% to 35.8% of the dry rise above inlet at 0.04 kg/s | Specify foil shim, bonded, or clamped interface and keep the O-ring sealing land clean and dry |
| Structural stiffness | First dry modes 601.4 to 606.3 Hz | Large margin above the 100 Hz launch stiffness project requirement |
| Proof pressure | 300/600 kPa opens pin tips 0.269/0.538 mm and partially unloads the O-ring | Confirm MEOP/proof factor basis, validate by proof test, and protect lid-to-core contact |
| Credibility | Solution-verified; not test-validated | Perform flow, thermal, proof-pressure, and vibration testing before flight release |

### Headline Performance at 0.04 kg/s (Dry Bolted Contact, h = 2000 W/(m².K))

| Variant | Total dP (kPa) | Pumping power (W) | Tmax Pad 1 dry / bonded (°C) | R_th dry / bonded (°C/W) |
|---|---:|---:|---:|---:|
| v1_serpentine | 3.07 | 0.1154 | 47.75 / 40.15 | 0.1137 / 0.0757 |
| v2_parallel | 2.28 | 0.0856 | 61.56 / 48.88 | 0.1828 / 0.1194 |
| v3_pinfin | 2.29 | 0.0859 | 52.79 / 42.84 | 0.1390 / 0.0892 |

The complete 12-case hydraulic matrix, 72-case CHT matrix, modal results, and proof-pressure results are in Sections 5 and 6. Detailed methods, assumptions, and all plots are in [`docs/cfd_fea_report.md`](docs/cfd_fea_report.md).

---

## Product Breakdown

| Subsystem | Geometry | Function |
|---|---|---|
| `coldplate_base` | 160 x 120 x 14 mm plate, R8 corners, four lugs, two port bosses, internal core | Structural chassis, heat spreader, flow manifold, and mounting interface |
| `coldplate_lid` | 160 x 120 x 4 mm cover, two raised pads, 12 M4 clearance holes, 8 M3 pad holes | Seals the cavity and provides flat thermal interfaces for the compute and power modules |
| `oring_seal` | 1.80 x 1.35 mm compressed stadium section on the X = +/-65.5, Y = +/-45.5, R6 centerline | Static face seal between base and lid |
| `fluid_domain` | Watertight cavity plus inlet and outlet stalks minus the active core | Conformal coolant volume for CHT CFD and wetted-area calculations |

### Key Dimensions

| Parameter | Value |
|---|---|
| Plate footprint | 160.0 x 120.0 mm, R8.0 vertical corners |
| Base height | 14.0 mm, Z = 0 to 14.0 |
| Lid and pads | Lid Z = 14.0 to 18.0, pads Z = 18.0 to 19.5 |
| Cavity | 122.0 x 82.0 x 11.0 mm, R2.5 corners, Z = 3.0 to 14.0 |
| V3 pin-fin core | 98 pins of Ø4.0 on a staggered grid, X = -48.0 to +48.0, 11.0 mm headers |
| Primary pad | 52.0 x 52.0 mm at (-26, 0), R3 corners, 4 M3 holes |
| Secondary pad | 34.0 x 52.0 mm at (+34, 0), R3 corners, 4 M3 holes |
| Port bosses | Ø12.0 mm, 18.0 mm protrusion, 1.0 mm tip chamfer, R1.0 base fillet |
| Port bores | Ø6.0 mm at Y = -35, Z = 7.25 inlet and Y = +35, Z = 7.25 outlet centerline |
| Mounting lugs | 4 ears at (+/-64, +/-68), 16 mm wide, R8 tip to Y = +/-76, 8.0 mm tall, M5 clearance |
| Base M4 holes | 12 places at X = +/-72, Y = +/-52 and Y = 0, Ø3.3 x 9.0 mm blind |
| O-ring gland | 2.4 mm wide x 1.35 mm deep, 0.30 mm radial clearance per side, R0.4 root fillets |
| Overall envelope | 196.0 x 152.0 x 19.5 mm |

---

## Configuration, Drawings, and Manufacturing

### Variant Configurations

| Check or Metric | V1 Serpentine | V2 Parallel | V3 Pin-Fin |
|---|---|---|---|
| Core geometry | 6 baffles, 7 passes | 11 fins, 12 channels | 98 pins, staggered grid |
| Watertight solids | 4 of 4 PASS | 4 of 4 PASS | 4 of 4 PASS |
| Fluid single connected body | PASS | PASS | PASS |
| Pairwise volume interference | 0 of 6 pairs | 0 of 6 pairs | 0 of 6 pairs |
| `coldplate_base` volume (cm³) | 178.918 | 187.774 | 177.709 |
| `coldplate_lid` volume (cm³) | 82.200 | 82.200 | 82.200 |
| Dry assembly mass (g) | 706.168 | 730.081 | 702.904 |
| `fluid_domain` volume (cm³) | 97.322 | 88.465 | 98.531 |
| Coolant mass at 1065 kg/m³ (g) | 103.648 | 94.215 | 104.935 |
| Wetted convective area (cm²) | 378.209 | 454.755 | 368.599 |
| Overall bbox X x Y x Z (mm) | 196.0 x 152.0 x 19.5 | 196.0 x 152.0 x 19.5 | 196.0 x 152.0 x 19.5 |

Dry assembly mass uses 2700 kg/m³ for 6061-T6 aluminum and 1300 kg/m³ for the EPDM/Viton O-ring. Wetted area is the measured `fluid_domain` surface area minus the two circular port end caps at X = +/-98 mm.

### Bill of Materials

| # | Body or Medium | Material | Density | Qty | Manufacturing or Source | Notes |
|---|---|---|---|---:|---|---|
| 1 | `coldplate_base` | 6061-T6 aluminum | 2700 kg/m³ | 1 | CNC milling, 3-axis with bore and groove operations | Integral lugs, bosses, O-ring gland, and internal core |
| 2 | `coldplate_lid` | 6061-T6 aluminum | 2700 kg/m³ | 1 | CNC milling | Two raised thermal pads and 12 M4 clearance holes |
| 3 | `oring_seal` | EPDM or Viton elastomer | 1300 kg/m³ | 1 | Molded O-ring, compressed stadium representation | 1.80 x 1.35 mm section, 0.30 mm radial clearance per side |
| 4 | `fluid_domain` | 50/50 water-glycol | 1065 kg/m³ | 1 | CFD volume, not a manufactured part | Conformal to cavity, port bores, and active core |
| 5 | M4 lid screws | Not modeled as solids | n/a | 12 | Purchased fasteners, optional for future assembly release | Represented by Ø3.3 base tapped holes and Ø4.5 lid clearance holes |
| 6 | M5 mounting screws | Not modeled as solids | n/a | 4 | Purchased fasteners, optional for future assembly release | Represented by Ø5.5 lug clearance holes |

No separate M4 or M5 bolt solids are included in the four-body study model. This follows the study specification and avoids adding fastener parts to the CHT and modal FEA body set.

### Drawing Package and Release Status

Three standalone ISO A3 landscape sheets follow ASME Y14.5-2018, ISO 2768-mK, and third-angle projection. The Rev B2 release sets Document status to `FOR MFG` and Revision to `Rev B2`, matching the unsigned `Approved by: N/A` title block. Each sheet is saved as a native SolidCraft `.scdwg` that references `variants/coldplate_v3_pinfin.sc`, together with a vector PDF and a 300 DPI PNG. The combined package PDF is `drawings/coldplate_v3_drawing_package_revB2.pdf`. Prior Rev B outputs are retained under `drawings/archive/revB/`.

| Sheet | Drawing | Title | Sheet Contents |
|---|---|---|---|
| 1/3 | `CP-101-ASSY` | AVIONICS COLD PLATE ASSY | Top view 0.75:1, Section A-A 1:1 at Y = -35.0, iso 0.6:1, balloons 1/2/3, BOM, assembly notes |
| 2/3 | `CP-101-001` | COLDPLATE BASE | Top view 0.75:1, Section B-B 1:1 at Y = -35.0, circular Detail C callout and 3:1 detail, full dimensions and GD&T |
| 3/3 | `CP-101-002` | COLDPLATE LID | Top view 0.75:1, Section D-D 1.5:1 at Y = +21.0, iso 0.5:1, plate-edge datums, pad GD&T, manufacturing notes |

Files per sheet: `drawings/<ID>_revB2.scdwg`, `drawings/<ID>_revB2.pdf`, `drawings/<ID>_revB2.png`. Build and export all three with `python3 scripts/drawings/build_drawings.py --sheet all`. The detailed Rev B2 cleanup record and drawing file verification notes are preserved in Appendix B.

**General tolerance audit note:** the released Rev B2 drawings cite ISO 2768-mK. Industry standards summaries checked in December 2026 indicate that ISO 2768-1:1989 was withdrawn in November 2026 and replaced by ISO 2768:2026, and ISO 2768-2:1989 was withdrawn in February 2021 and replaced by ISO 22081:2021. These changes were not confirmed on the ISO catalogue website, and the released drawings were not modified. Confirm the applicable edition before the next drawing revision.

### CAD Build and Parametric System

The model was built in SolidCraft in three staged batches and then branched into three variants. Every feature is named and every driving dimension is stored as a named parameter. Running `scripts/rebuild_all.sh` rebuilds every model from scratch and ends with `REBUILD CHECK: PASS`; saved `.sc` files match the scripted rebuild to within 0.02 mm³ per body. Full batch tables and the script list are in Appendix A.

| Stage | Scope | Key output |
|---|---|---|
| Batch 1 | Params, base blank, lugs, port bosses, cavity, O-ring gland, holes, lid, O-ring | `coldplate_master.sc` outer shell, lid, and seal |
| Batch 2 | 0.6 mm finishing chamfers on lid top, base bottom, lug tops, and pad tops | Sharp Z = 14 seam, hole rims, sealing land, and internal fluid edges |
| Batch 3 | Variant baffles, fins, or pins plus conformal fluid domain | `variants/*.sc` and `fluid_domain` per variant |

### Design and Manufacturing Notes

| Item | Configuration or requirement |
|---|---|
| Base and lid material | 6061-T6 aluminum, 2700 kg/m³, high thermal conductivity and good CNC machinability |
| Seal | EPDM or Viton compressed stadium O-ring; 1.80 x 1.35 mm section; keep gland and sealing land clean and dry |
| Coolant | 50/50 water-glycol with corrosion inhibition and freeze protection; analyzed at 25 °C inlet |
| Core fabrication | 11 mm deep cavity; 2 mm baffles or fins, or Ø4 mm pins, all integral to the base |
| Port machining | Ø6 mm through bores and Ø6 mm port bores; port boss tip chamfer 1.0 mm; base fillets R1.0 |
| Finishing | Deburr exposed edges, keep internal fluid edges sharp for predictable CFD geometry; 0.6 mm breaks only on specified exterior edges |
| Lid-to-core interface | Drawing note calls for dry metal-to-metal contact with optional die-cut foil shim on pin tips only; do not apply thermal grease to wetted surfaces or sealing land. Analysis recommends foil shim, bonded, or clamped interface because dry contact costs 33% to 36% of the Pad 1 temperature rise above inlet at 0.04 kg/s |

The O-ring centerline is a rounded rectangle at X = +/-65.5 mm, Y = +/-45.5 mm, with R6.0 corners. The groove is 2.4 mm wide and 1.35 mm deep; the seal has 0.30 mm radial clearance per side and touches the groove floor at Z = 12.65 mm and the lid underside at Z = 14.0 mm with zero volume overlap. The inlet port is on the -X face at Y = -35 mm and the outlet port is on the +X face at Y = +35 mm, both at Z = 7.25 mm, giving opposite-corner Z-flow.

### Geometry and Model Quality Checks

| Check | Result |
|---|---|
| Watertight bodies | PASS for all 4 bodies in all 3 variants |
| Single connected fluid body | PASS for all 3 variants, one closed shell each |
| Pairwise solid volume interference | PASS, 0 interferences across all 6 body pairs per variant |
| O-ring volume overlap | PASS, 0 overlap against base and lid |
| O-ring groove excluded from fluid | PASS, fluid bbox limited to cavity and port stalks, no toroidal fluid volume |
| Core volume against analytic hand calculation | PASS, within 0.001 mm³ for all three cores |
| Finishing chamfer scope | PASS, Z = 14 seam, hole rims, sealing land, and internal edges remain sharp |
| Rev B rebuild | PASS, `REBUILD CHECK: PASS`, 4 of 4 watertight solids per variant, one connected fluid body, 0 interferences across all 6 pairs, base plus fluid volume spread within 0.01 cm³ across variants |
| Rev B2 drawing package | PASS, 3 standalone A3 sheets; vector PDF and 300 DPI PNG per sheet plus combined PDF; drawing check reports only intentional overridden dimensions |

### Study Data Package

| File | Bodies | Intended use |
|---|---|---|
| `exports/<variant>/<variant>_assembly.step` | `coldplate_base`, `coldplate_lid`, `oring_seal` | Modal FEA of dry mechanical assembly, CAD review, mass properties |
| `exports/<variant>/<variant>_fluid.step` | `fluid_domain` | CHT CFD fluid volume meshing and wetted-surface extraction |
| `exports/<variant>/<variant>_cht_full.step` | All 4 bodies in one coordinate frame | Coupled CHT setup, conjugate interface mapping, full assembly review |

All STEP files use the SolidCraft coordinate system: X is plate length, Y is plate width, Z is upward from the base bottom at Z = 0.

---

## Analysis Requirements and Verification Basis

The project was checked against the following requirements and evidence. Project-defined gates are labeled as project requirements; standards citations identify the reporting and verification framework, not formal certification. The 100 Hz stiffness target, proof pressures, and MEOP/proof-factor basis are project inputs that should be confirmed against the responsible launch or pressure-system requirements before flight release.

| ID | Requirement or acceptance criterion | Verification method | Result | Basis or source |
|---|---|---|---|---|
| R1 | Four watertight bodies, one connected fluid domain, zero solid interference, zero O-ring overlap | SolidCraft rebuild, metric checker, audit JSON | PASS for all variants | Project geometry requirement; ASME Y14.5-2018 and ASME Y14.100-2017 document control |
| R2 | Three-sheet ASME Y14.5-2018 A3 drawing package, Rev B2 FOR MFG, ISO 2768-mK general note | Drawing build, vector PDF merge, sheet checks, visual inspection | PASS; ISO 2768 edition audit note remains open | ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013; ISO 2768-mK project note |
| R3 | 12 steady hydraulic cases native, inlet/outlet and mid-core plane mass balance below 1.0% | Steady SIMPLE finite-volume solve; plane flux integration | max inlet/outlet 0.315%; max mid-core 0.817%; PASS | Project hydraulic gate; conservation check per ASME V&V 20-2009 |
| R4 | V1/V2 core total pressure drop strictly positive and consistent with Shah-London friction plus minor losses; exact ratio documented | Core total-pressure integrals; laminar friction benchmark | V1 ratio 4.05 to 11.71, K per U-turn 3.70 to 4.21; V2 flow-weighted ratio 1.28 to 2.71; PASS with maldistribution note | Project hydraulic gate; Shah-London laminar fRe; ASME V&V 20-2009 |
| R5 | V2 channel shares sum to 100.0% +/- 1.0% of mass flow without transient artifacts | Mid-core channel flux integration, signed sum, steady convergence checks | sum 99.999% to 100.000%; PASS for sum; 5 to 7 channels have steady reverse flow, an open design action | Project hydraulic gate |
| R6 | CHT energy balance below 1.0% for all 72 contact-level cases | Global inlet/outlet enthalpy balance | max 0.445%; PASS | Project gate; ASME V&V 20-2009 |
| R7 | CHT fluid mass balance below 0.5% for all 72 cases | Outlet mass flux integration | max 3.78e-06%; PASS | Project gate |
| R8 | Finer CHT grid check at 0.04 kg/s dry 2000 W/(m².K) for V1 and V3 | 261 x 203 x 52 grid, single contact case each | V1 -5.25% Tmax Pad 1, -11.02% R_th; V3 -3.52% Tmax Pad 1, -6.69% R_th; reported | Project grid-sensitivity check; ASME V&V 20-2009 |
| R9 | First dry-assembly mode above 100 Hz | Modal FEA with 1.0 kg Pad 1 and 0.5 kg Pad 2 point masses | 603.3 Hz (V1), 606.3 Hz (V2), 601.4 Hz (V3); PASS | Project launch stiffness requirement (source to confirm); NASA-STD-5001B notes frequency constraints may come from other requirements |
| R10 | Proof-pressure case at 300 and 600 kPa with reaction equilibrium below 0.1% and reported lid, pin, O-ring, and fillet metrics | Unilateral contact FEA with refined fillet mesh; applied versus reaction force check | equilibrium error 2.23e-08%; lid bowing 0.108/0.216 mm; pin opening 0.269/0.538 mm; PASS with design action | Project proof-pressure cases; NASA-STD-5001B margin-of-safety concept; proof factor and pressure classification open |
| R11 | Validation status stated explicitly | Assessment of available test data | Solution-verified, not test-validated; no experimental dataset exists | ASME V&V 20-2009; ASME V&V 10-2019; NASA-STD-7009B; AIAA G-077-1998 |
| R12 | Solver and driver regression tests | Automated test suites and straight-duct benchmark | AK-Vortex workspace tests passed, 0 failed; CrucibleFEA 84 tests passed; box duct steady dp 0.686 Pa versus fully developed analytic 0.584 Pa (17% high on the coarse grid) | Software verification; NASA-STD-7009B verification evidence |

---

## CFD and CHT Analysis

### Scope and Method

- **Hydraulic cases:** 3 variants x 4 mass flows (0.02, 0.04, 0.06, 0.08 kg/s), 12 steady cases. Solver: AK-Vortex steady incompressible SIMPLE finite-volume method on the existing voxel fluid grid 196 x 82 x 11 (1.0 mm cells, 88,356 fluid cells), with Rhie-Chow face fluxes, fixed mass flow at the inlet, and fixed pressure at the outlet.
- **Coolant:** 50/50 water-glycol, rho = 1065 kg/m³, mu = 3.7 mPa.s, cp = 3320 J/(kg.K), k = 0.405 W/(m.K). All channel Reynolds numbers are laminar; no turbulence model is used.
- **CHT cases:** 196 x 152 x 39 grid (1.0 x 1.0 x 0.5 mm); Pad 1 150 W over 52 x 52 mm, Pad 2 50 W over 34 x 52 mm; external walls adiabatic; contact conductance levels bonded, 1e5, 1e4, 8e3, 2e3, and 1e3 W/(m².K), giving 72 steady thermal cases.
- **Finer CHT check:** V1 and V3 at 0.04 kg/s dry 2000 W/(m².K) on a 261 x 203 x 52 grid (0.75 mm lateral, 0.375 mm vertical).
- **Convergence handling:** V2 0.02/0.04 and V3 all flows reached relative velocity change below 1e-4. V1 0.02 and V2 0.08 ran 300 outer iterations with momentum residuals about 2e-5 and 8e-5 of scale. V1 0.04, 0.06, 0.08 and V2 0.06 show a residual pseudo-time limit cycle at inlet-port Re 2317 to 4633 and serpentine U-turns; their reported fields are averages of the final 80 outer iterations, with final momentum residuals 2.5e-3, 3.5e-3, 8.6e-3, and 5.8e-5 respectively. This is documented as a model limitation, not hidden.

### Hydraulic Results

Core total pressure drop is defined as a mass-weighted total-pressure loss between core sections: V1 pass 1 at X = -57.5 mm to pass 7 at X = +57.5 mm; V2 flow-weighted per-channel total pressure between X = -48.5 and +48.5 mm; V3 mass-weighted total pressure between X = -48.5 and +48.5 mm. `K_eff = dP_total / (0.5 rho v_port^2)` uses the 6 mm port velocity.

| Variant | m_dot (kg/s) | Re inlet | Re core | dP total (kPa) | dP core total (Pa) | K_eff | Pumping power (W) | Inlet/outlet mass err (%) | Mid-core mass err (%) | rel dU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 0.02 | 1158 | 514.8 | 0.981 | 521.1 | 4.18 | 0.0184 | +0.315 | -0.001 | 2.09e-04 |
| v1_serpentine | 0.04 | 2317 | 1029.6 | 3.072 | 1732.6 | 3.27 | 0.1154 | +0.159 | -0.002 | 3.09e-02 |
| v1_serpentine | 0.06 | 3475 | 1544.4 | 6.222 | 3606.4 | 2.94 | 0.3506 | +0.106 | +0.007 | 5.60e-02 |
| v1_serpentine | 0.08 | 4633 | 2059.2 | 10.371 | 6027.2 | 2.76 | 0.7791 | +0.080 | +0.002 | 1.16e-01 |
| v2_parallel | 0.02 | 1158 | 56.3 | 0.727 | 46.2 | 3.09 | 0.0137 | +0.314 | -0.000 | 8.96e-05 |
| v2_parallel | 0.04 | 2317 | 112.6 | 2.279 | 139.2 | 2.43 | 0.0856 | +0.158 | -0.000 | 9.76e-05 |
| v2_parallel | 0.06 | 3475 | 168.9 | 4.622 | 268.7 | 2.19 | 0.2604 | +0.106 | -0.000 | 2.66e-03 |
| v2_parallel | 0.08 | 4633 | 225.2 | 7.761 | 433.6 | 2.06 | 0.5830 | +0.079 | -0.001 | 4.04e-03 |
| v3_pinfin | 0.02 | 1158 | 39.3 (24.0) | 0.725 | 52.1 | 3.09 | 0.0136 | +0.314 | +0.687 | 9.31e-05 |
| v3_pinfin | 0.04 | 2317 | 78.6 (47.9) | 2.288 | 172.9 | 2.44 | 0.0859 | +0.158 | +0.817 | 9.76e-05 |
| v3_pinfin | 0.06 | 3475 | 117.9 (71.9) | 4.672 | 353.6 | 2.21 | 0.2632 | +0.106 | +0.774 | 9.65e-05 |
| v3_pinfin | 0.08 | 4633 | 157.2 (95.9) | 7.848 | 577.8 | 2.09 | 0.5895 | +0.079 | +0.738 | 9.92e-05 |

**Reading the table:** for V3 the core column lists pin-bank `Re_d,max` with `Re_d,open` in parentheses, giving 39.3 (24.0), 78.6 (47.9), 117.9 (71.9), and 157.2 (95.9). All 12 cases have mass balance error below 1.0% at both inlet/outlet and mid-core planes. V1/V2 core pressure drops are strictly positive in every case.

**Friction and scaling summary:**

| Variant | Channel Re range | Shah-London straight dP range (Pa) | Core total dP range (Pa) | Ratio core/straight | Flow-weighted Shah ratio | Minor-loss metric |
|---|---:|---:|---:|---:|---:|---|
| v1_serpentine | 514.8 to 2059.2 | 128.7 to 514.9 | 521.1 to 6027.2 | 4.05 to 11.71 | n/a | K per U-turn 3.70 to 4.21 (6 turns) |
| v2_parallel | 56.3 to 225.2 | 6.9 to 27.8 | 46.2 to 433.6 | 6.66 to 15.62 | 1.28 to 2.71 | top-2 absolute flow share 72.1% to 83.4%; 5 to 7 reverse channels |

Log-log pressure-drop exponents are physically consistent with laminar friction (mass flow to the first power) plus inertial minor losses and port or entry losses (mass flow squared): total device dP exponents V1 1.70, V2 1.70, V3 1.72; core total-pressure exponents V1 1.77, V2 1.61, V3 1.74. `K_eff` decreases with flow (V1 4.18 to 2.76, V2 3.09 to 2.06, V3 3.09 to 2.09) as inertial losses grow relative to the port dynamic head.

For V1 the core total pressure drop equals the Shah-London straight-channel friction for 7 x 112 mm passes plus six 180 degree U-turn minor losses with an implied K per turn of 3.70 to 4.21, nearly constant across the sweep; the ratio to straight friction alone rises from 4.05 to 11.71 as inertial turn losses dominate. For V2 the core total pressure drop weighted by actual channel flows is 1.28 to 2.71 times the Shah-London friction at those actual channel Reynolds numbers, consistent with entry, exit, and mixing losses. The much larger ratio to uniform-flow straight friction (6.66 to 15.62) is caused by the severe manifold maldistribution, not a friction-correlation failure.

![Flow sweep curves](analysis/plots/02_flow_sweep_curves.png)

*Figure 02. Dry and bonded overall thermal resistance and pumping power versus mass flow.*

### V2 Parallel Channel Flow Split

Channel shares are signed percentages of the inlet mass flow (+X is the core flow direction). The sum column is a mid-core mass balance check, not a renormalization.

| m_dot (kg/s) | Sum (% of m_dot) | Top-2 absolute share (%) | Reverse channels | Channel percentages (channels 1 to 12) |
|---:|---:|---:|---:|---|
| 0.02 | 100.000 | 83.4 | 5 | 48.59, 54.05, 2.89, -2.33, -3.47, -3.00, -2.00, -0.74, 0.69, 1.98, 2.32, 1.02 |
| 0.04 | 100.000 | 80.1 | 7 | 53.46, 59.10, 6.27, -0.44, -2.97, -2.66, -1.91, -0.91, 0.30, 1.09, -1.73, -9.61 |
| 0.06 | 100.000 | 73.6 | 6 | 56.21, 61.47, 7.80, 2.43, -1.28, -2.41, -1.62, -0.52, 0.70, 1.38, -5.02, -19.13 |
| 0.08 | 99.999 | 72.1 | 5 | 57.67, 63.24, 8.00, 2.92, 0.99, -0.53, -0.88, -0.36, 0.43, 0.55, -8.15, -23.87 |

The steady calculation confirms that the V2 maldistribution is a genuine feature of the locked Z-type manifold, not an early-transient LBM artifact. The inlet jet aligned with channels 1 and 2 drives 103% to 121% of net flow through the first two channels, while 5 to 7 other channels carry steady reverse flow and close the header recirculation loop. The signed share sums to 100.0% of inlet flow within 0.001%. Uniform-flow manifold redesign or flow balancing is required if V2 is to be considered for thermal service; no CAD change was made in this study.

![V2 header maldistribution](analysis/plots/04_v2_header_maldistribution.png)

*Figure 04. V2 parallel-channel flow split; bars below zero are steady reverse flow, not a transient artifact.*

### Thermal Results

All 72 sweep cases (12 flows x 6 contact levels) were solved on the steady hydraulic fields. Baseline is dry bolted contact h = 2000 W/(m².K); bonded upper bound in parentheses.

| Variant | m_dot | Tmax Pad 1 dry / bonded (°C) | Tmax Pad 2 dry / bonded (°C) | dT Pad 1 dry (°C) | dT Pad 2 dry (°C) | R_th dry / bonded (°C/W) | Coolant dT (°C) | Energy error dry (%) | Fluid mass error (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 0.02 | 50.91 / 42.15 | 40.90 / 35.12 | 11.25 | 7.00 | 0.1295 / 0.0857 | 3.00 | -0.377 | -5.6e-07 |
| v1_serpentine | 0.04 | 47.75 / 40.15 | 38.01 / 33.32 | 10.26 | 5.78 | 0.1137 / 0.0757 | 1.50 | -0.410 | -1.6e-06 |
| v1_serpentine | 0.06 | 46.86 / 39.60 | 37.21 / 32.83 | 9.97 | 5.44 | 0.1093 / 0.0730 | 1.00 | -0.402 | 1.6e-06 |
| v1_serpentine | 0.08 | 46.68 / 39.44 | 37.05 / 32.68 | 9.97 | 5.48 | 0.1084 / 0.0722 | 0.75 | -0.404 | -1.5e-06 |
| v2_parallel | 0.02 | 68.35 / 55.50 | 53.82 / 46.02 | 17.90 | 13.83 | 0.2168 / 0.1525 | 3.01 | -0.069 | -2.0e-06 |
| v2_parallel | 0.04 | 61.56 / 48.88 | 47.32 / 39.37 | 15.09 | 11.02 | 0.1828 / 0.1194 | 1.50 | -0.287 | -2.2e-06 |
| v2_parallel | 0.06 | 57.17 / 45.24 | 44.39 / 36.83 | 14.62 | 9.55 | 0.1609 / 0.1012 | 1.00 | -0.299 | 1.3e-06 |
| v2_parallel | 0.08 | 55.73 / 44.46 | 43.87 / 36.72 | 14.89 | 9.51 | 0.1536 / 0.0973 | 0.75 | -0.199 | -4.1e-07 |
| v3_pinfin | 0.02 | 57.96 / 46.01 | 46.33 / 37.39 | 14.44 | 9.46 | 0.1648 / 0.1050 | 3.00 | -0.291 | -1.3e-06 |
| v3_pinfin | 0.04 | 52.79 / 42.84 | 41.89 / 34.85 | 12.37 | 8.06 | 0.1390 / 0.0892 | 1.50 | -0.258 | -6.8e-08 |
| v3_pinfin | 0.06 | 50.54 / 41.51 | 40.10 / 33.91 | 11.47 | 7.26 | 0.1277 / 0.0825 | 1.00 | -0.329 | 3.1e-06 |
| v3_pinfin | 0.08 | 49.35 / 40.83 | 39.16 / 33.43 | 10.94 | 6.80 | 0.1218 / 0.0791 | 0.75 | -0.357 | -3.8e-06 |

CHT gates: maximum absolute energy balance error is 0.445% (target below 1.0%) over all 72 cases; maximum absolute fluid mass balance error is 3.78e-06% (target below 0.5%).

At 0.04 kg/s dry contact, V1 gives the lowest Pad 1 temperature (47.75 °C), V3 is intermediate (52.79 °C), and V2 is highest (61.56 °C). Bonding or a high-conductance interface lowers Pad 1 temperature by 7.60 °C (V1), 9.95 °C (V3), and 12.68 °C (V2) at 0.04 kg/s, showing that the lid-to-core interface is a primary thermal design lever.

![Pad temperature maps](analysis/plots/05_pad_temperature_maps.png)

*Figure 05. Top-face Pad 1 and Pad 2 temperature maps at 0.04 kg/s, dry 2000 W/(m².K), shared scale.*

![Thermal-hydraulic Pareto](analysis/plots/01_pareto_thermal_hydraulic.png)

*Figure 01. Thermal-hydraulic Pareto: peak Pad 1 temperature versus total inlet-to-outlet pressure drop, dry 2000 W/(m².K).*

![Port-centerline coolant contours](analysis/plots/06_fluid_contours_z7p25.png)

*Figure 06. Port-centerline coolant velocity magnitude and gauge pressure at Z = 7.25 mm, 0.04 kg/s, shared scales.*

### Contact Conductance Sensitivity

| Variant | h = 1000 | h = 2000 dry | h = 8000 foil | h = 1e5 | bonded | Dry-to-bonded penalty (%) |
|---|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 49.28 | 47.75 | 44.30 | 40.70 | 40.15 | 33.4 |
| v2_parallel | 66.07 | 61.56 | 54.32 | 49.50 | 48.88 | 34.7 |
| v3_pinfin | 55.03 | 52.79 | 48.16 | 43.55 | 42.84 | 35.8 |

The dry-to-bonded penalty denominator is the dry Pad 1 temperature rise above the 25 °C coolant inlet: `(Tmax,dry - Tmax,bonded) / (Tmax,dry - 25 °C) x 100`. It is not an absolute-temperature ratio and not a percentage of the bonded rise. The same percentage convention is used for all contact-conductance penalties in this section. The h = 8000 W/(m².K) foil-shim anchor recovers most of the bonded performance while preserving a bolted interface.

![Contact conductance sensitivity](analysis/plots/03_contact_conductance_sensitivity.png)

*Figure 03. Bolted lid-to-core contact conductance sensitivity at 0.02 to 0.08 kg/s; squares are dry 2000, diamonds are foil shim 8000, and stars or dotted lines are bonded.*

### Finer-Grid CHT Check

| Variant | Base Tmax Pad 1 (°C) | Fine Tmax Pad 1 (°C) | Shift (%) | Base R_th (°C/W) | Fine R_th (°C/W) | Shift (%) |
|---|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 47.75 | 45.24 | -5.25 | 0.1137 | 0.1012 | -11.02 |
| v3_pinfin | 52.79 | 50.93 | -3.52 | 0.1390 | 0.1297 | -6.69 |

The fine check uses 261 x 203 x 52 cells (about 2.4x cell count). Percent shifts are `(fine - base) / base x 100`. The fine-grid voxelization resolves more contact and pad area: V1 contact area 0.009024 to 0.009577 m² (+6.1%), V3 contact area 0.008856 to 0.009269 m² (+4.7%), pad area 0.002704 to 0.002720 m² in both. The shifts combine finer thermal resolution with the larger resolved contact area; the coarse 1 mm / 0.5 mm production grid is conservative, since the finer grid gives lower Tmax Pad 1 and lower R_th.

### Interpretation and Design Findings

- V1 serpentine is the thermal-hydraulic leader at equal pumping power across the analyzed range. Its straight-pass friction plus six U-turn losses accounts for the core total pressure drop with a nearly constant implied K per turn of 3.70 to 4.21.
- V2 parallel is the weakest thermal option in the locked geometry. The inlet port aligned with channels 1 and 2 produces a strong Z-manifold recirculation with steady reverse flow in 5 to 7 channels; the channel share sum is conserved, but the flow is severely nonuniform.
- V3 pin-fin is intermediate. Its pin-bank Reynolds number is fully laminar (Re_d,max 39.3 to 157.2), so the pin array does not reach turbulent wake mixing at these flows.
- The lid-to-core contact conductance is a major thermal resistance. Dry bolted contact at 2000 W/(m².K) costs 33% to 36% of the Pad 1 temperature rise above inlet at 0.04 kg/s compared with a bonded interface; foil shim at 8000 W/(m².K) recovers most of that penalty.
- The coarse production CHT grid is conservative: refining to 261 x 203 x 52 lowers Tmax Pad 1 by 3.52% to 5.25% and R_th by 6.69% to 11.02% for V1 and V3 at 0.04 kg/s.

---

## Structural FEA

### Modal Analysis

Modal FEA uses the dry assembly with 6061-T6 base and lid, EPDM O-ring, 1.0 kg lumped on Pad 1 top nodes, 0.5 kg lumped on Pad 2 top nodes, four M5 lug hole surfaces fixed, lid tied to base at the 12 M4 bolt patches, and O-ring bonded to gland floor and lid underside.

| Variant | f1 (Hz) | f2 | f3 | f4 | f5 | f6 | f1 > 100 Hz |
|---|---:|---:|---:|---:|---:|---:|---|
| v1_serpentine | 603.3 | 1032.7 | 1266.1 | 1498.4 | 1796.3 | 2080.6 | PASS |
| v2_parallel | 606.3 | 1021.5 | 1270.1 | 1489.9 | 1775.3 | 2060.3 | PASS |
| v3_pinfin | 601.4 | 1028.6 | 1256.1 | 1501.2 | 1795.3 | 2075.8 | PASS |

![Modal shapes](analysis/plots/07_modal_shapes.png)

*Figure 07. Top-lid surface modal deflection shapes for modes 1, 2, and 3, normalized displacement magnitude.*

![Modal frequency spectrum](analysis/plots/08_modal_frequency_spectrum.png)

*Figure 08. Dry assembly modal frequencies for modes 1 to 6 against the 100 Hz launch target.*

### Proof-Pressure Analysis

Proof-pressure FEA applies 300 kPa and 600 kPa internal gauge pressure to the V3 wetted cavity, pin and port-bore walls, with 12 M4 bolt patches tied, four M5 lugs fixed, unilateral Z contact at Z = 14.0 mm with 50 µm penetration tolerance, and a locally refined T10 mesh around the R0.4 mm O-ring gland fillets.

| Pressure | Max lid bowing (mm) | Max pin opening (mm) | Max O-ring land opening (mm) | Mean O-ring land opening (µm) | Peak fillet von Mises (MPa) | Overall peak von Mises (MPa) | FoS fillet (yield 276 MPa) | Active contacts | Applied Fz (N) | Reaction Fz (N) | Equilibrium error (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 300 kPa | 0.1082 | 0.2689 | 0.0224 | 9.56 | 34.9 | 39.7 | 7.90 | 0 | -84.58 | 84.58 | 2.23e-08 |
| 600 kPa | 0.2165 | 0.5378 | 0.0448 | 19.13 | 69.8 | 79.4 | 3.95 | 0 | -169.16 | 169.16 | 2.13e-08 |

Global reaction equilibrium: applied versus reaction Fz closes to 2.23e-08% at 300 kPa and 2.13e-08% at 600 kPa, below the 0.1% gate. The 600 kPa fillet FoS is about 3.95 against a 276 MPa yield allowable. The unrefined base mesh gave a 600 kPa fillet peak of 55.1 MPa versus 69.8 MPa on the locally refined mesh, indicating mesh sensitivity in the local hotspot.

### Pin Opening, Roark Bounds, and Thermal Lift-Off

Pin opening is the maximum relative Z separation between the lid inner face and the underlying pin-fin top at the Z = 14.0 mm interface, positive when contact is lost. It is a local lid-bowing separation between bolts, not a failure of the bolted joint. At 300/600 kPa the lid bows about 0.108/0.216 mm and opens locally by 0.269/0.538 mm; the O-ring land opens 22.4/44.8 µm peak and unloads 1.7%/3.3% of the 1.35 mm gland compression at the peak (mean unloading 0.7%/1.4%).

Roark flat-plate bounds at 300 kPa: for the bolted lid span, the clamped and simply supported plate solutions give 0.074 mm and 0.259 mm central deflection; the FEA 0.108 mm lies inside those bounds. At 600 kPa the bounds scale linearly to 0.148 mm and 0.518 mm, bracketing the FEA 0.216 mm.

Thermal lift-off implication: the CHT baseline assumes a continuous dry bolted lid-to-core conductance of 2000 W/(m².K). At proof pressure the lid opens 0.27 to 0.54 mm locally at the pin tips and partially unloads the O-ring land, so a bolted-only design would see local contact degradation toward the 1000 W/(m².K) sensitivity case. At 0.04 kg/s the h = 1000 versus h = 2000 penalty is +1.5 °C for V1, +4.5 °C for V2, and +2.2 °C for V3; the bonded or clamped interface is required to preserve the dry-contact CHT performance under pressure.

### FEA Verification and Validation Status

- **Verified:** reaction equilibrium below 0.1%; mesh sensitivity reported; mesh and tie constraints verified; Roark flat-plate bounds bracket the FEA bowing; modal and proof drivers are covered by CrucibleFEA unit tests (84 tests passed).
- **Not test-validated:** no hammer modal test, pressure proof test, or thermal-vacuum test data exist in the project. The modal and proof results are solution-verified, not experimentally validated.
- **Open project inputs:** confirm the source of the 100 Hz launch stiffness requirement, define MEOP and proof factor, classify the cold plate as a pressure vessel or pressurized component per NASA-STD-5001B and ANSI/AIAA S-080, and confirm the controlling definition (drawing versus STEP model) under ASME Y14.41-2026.

---

## Analysis Verification and Quality Gates

Maximum inlet/outlet plane mass balance error: `0.315%`; maximum mid-core plane error: `0.817%`. V2 channel share sum deviation: `0.001%` of mass flow. CHT energy balance max: `0.445%`; CHT fluid mass balance max: `3.78e-06%`. FEA proof reaction equilibrium max: `2.23e-08%`.

| Gate or check | Target | Measured | Status |
|---|---:|---:|---|
| 12 hydraulic cases native, no rescaling | 12 of 12 | 12 of 12 completed | PASS |
| Inlet/outlet plane mass balance | below 1.0% | max 0.315% | PASS |
| Mid-core plane mass balance | below 1.0% | max 0.817% | PASS |
| V1/V2 core total pressure drop | positive | all 12 positive | PASS |
| V2 channel split sum | 100.0% +/- 1.0% | 99.999% to 100.000% | PASS |
| CHT energy balance, 72 cases | below 1.0% | max 0.445% | PASS |
| CHT fluid mass balance, 72 cases | below 0.5% | max 3.78e-06% | PASS |
| Finer CHT grid check | reported | V1 -5.25% Tmax / -11.02% R_th; V3 -3.52% / -6.69% | Complete, coarse grid conservative |
| Modal first mode | above 100 Hz | 601.4 to 606.3 Hz | PASS |
| FEA reaction equilibrium | below 0.1% | max 2.23e-08% | PASS |
| Straight-duct solver benchmark | analytic comparison | 0.686 Pa versus 0.584 Pa fully developed analytic (17% high on the coarse grid); mass error about 1e-12% | PASS |
| Solver and FEA regression tests | all pass | AK-Vortex workspace tests passed; CrucibleFEA 84 of 84 passed | PASS |
| Geometry rebuild and interference | all pass | 4 of 4 watertight bodies; 0 interference across 6 pairs per variant | PASS |
| Plot and report agreement | numerical agreement | 9 plots regenerated and inspected against docs/cfd_fea_report.md | PASS |
| Experimental validation | test correlation | no test data available | Open, not validated |

**Credibility and validation statement (NASA-STD-7009B, ASME V&V 10-2019, ASME V&V 20-2009):** the models are solution-verified with documented conservation, equilibrium, grid-sensitivity, and regression-test evidence. Validation against independent experimental data has not been performed. Formal NASA-STD-7009B capability and results factor ratings, quantitative uncertainty quantification, and risk acceptance are not claimed; the limitations and open items in this README define the current credibility boundary. Backup data are in `docs/cfd_fea_report.md`, `analysis/results/`, and `audit/verification.json`.

![Sanity checks](analysis/plots/09_sanity_checks.png)

*Figure 09. Core pressure drop compared with laminar friction benchmarks, log-log pressure-drop scaling, and the CHT energy-balance histogram.*

---

## Design Implications and Real-World Usage

### Variant Selection and Equal-Pumping-Power Comparison

Equal-pumping-power dry Pad 1 comparison (dry bolted 2000 W/(m².K)). Values are log-log fits of the four CHT-dry points per variant, evaluated at fixed pumping power; 0.5 W is included as a within-range anchor. 1.0 W is extrapolated beyond the 0.08 kg/s sweep (maximum sweep pumping power: V1 0.78 W, V2 0.58 W, V3 0.59 W).

| P_pump (W) | V1 dT / Tmax (°C) | V2 dT / Tmax (°C) | V3 dT / Tmax (°C) | Lowest Tmax |
|---:|---:|---:|---:|---|
| 0.05 | 24.30 / 49.30 | 38.29 / 63.29 | 29.42 / 54.42 | v1_serpentine |
| 0.25 | 22.46 / 47.46 | 32.89 / 57.89 | 25.81 / 50.81 | v1_serpentine |
| 0.50 | 21.71 / 46.71 | 30.80 / 55.80 | 24.40 / 49.40 | v1_serpentine |
| 1.00 | 20.98 / 45.98 | 28.85 / 53.85 | 23.07 / 48.07 | v1_serpentine |

Optional product dT_Pad1 x P_pump (°C.W) at the same fixed pumping powers:

| P_pump (W) | V1 | V2 | V3 |
|---:|---:|---:|---:|
| 0.05 | 1.22 | 1.91 | 1.47 |
| 0.25 | 5.61 | 8.22 | 6.45 |
| 0.50 | 10.85 | 15.40 | 12.20 |
| 1.00 | 20.98 | 28.85 | 23.07 |

**Selection:** V1 serpentine is recommended as the baseline thermal-hydraulic core for the 0.02 to 0.08 kg/s envelope because it gives the lowest dry Pad 1 temperature at every equal-pumping-power point. V3 pin-fin is the second choice when a distributed pin array or structural or manufacturing considerations are preferred, but it is about 3 °C warmer than V1 at 0.25 W fixed pumping power and its pin tips open under proof pressure. V2 should not be selected without a manifold redesign, because the locked Z-type header sends most flow through channels 1 and 2 and drives steady reverse flow in 5 to 7 channels.

### V2 Manifold Redesign Requirement

The V2 flow split is a geometry issue, not a solver artifact. The inlet port is aligned with channels 1 and 2 and the outlet port with channels 11 and 12; the resulting header momentum and friction produce a recirculation loop. Design options to evaluate in a future revision include symmetric or center-fed porting, a distribution plenum or baffle in each header, larger header cross-section, or flow restrictors at the first channels. Acceptance should be a channel share within 8.33% plus or minus a defined tolerance with all channels forward, verified with the same steady solver and a test coupon.

### V3 Pin-Fin Position

V3 provides a distributed pin-fin array (wetted area 368.6 cm²), but at the specified mass flows its pin-bank Reynolds number is only Re_d,max 39.3 to 157.2, fully laminar, so it does not realize a turbulent wake-mixing advantage. V3 is intermediate in thermal performance. If V3 is selected for other reasons, the lid-to-pin contact and pin opening at proof pressure must be addressed with a bonded or clamped interface or a foil shim, and the pin-tip opening at proof pressure must be addressed in the joint design for the intended mounting preload.

### Thermal Interface and Proof-Pressure Actions

The CHT results show that the lid-to-core interface is a primary thermal resistance. At 0.04 kg/s, dry 2000 W/(m².K) contact costs 33.4% (V1), 34.7% (V2), and 35.8% (V3) of the dry Pad 1 rise above inlet compared with a bonded interface. A foil shim at 8000 W/(m².K) recovers most of the benefit while keeping a bolted lid. The released drawing note allows a dry interface with optional die-cut foil shim on pin tips only. The analysis supports specifying a foil shim or a bonded or clamped interface as the baseline, keeping the O-ring gland and sealing land clean and dry.

At 300/600 kPa proof pressure the lid opens 0.269/0.538 mm at the pin tips, opens the O-ring land by 22.4/44.8 µm peak, and unloads 1.7%/3.3% of the gland compression. If the joint relies on dry metal-to-metal contact, this lift-off can degrade conductance toward the 1000 W/(m².K) case and raise Pad 1 temperature by up to 4.5 °C for V2, 2.2 °C for V3, and 1.5 °C for V1 at 0.04 kg/s. Confirm the proof pressure, MEOP, proof factor, and pressure-vessel classification, and run a proof-pressure test before flight release.

### Operating Envelope and Application Guidance

| Parameter | Range or value | Design use |
|---|---|---|
| Heat load | 150 W Pad 1 + 50 W Pad 2 (200 W total) | Baseline avionics and humanoid compute thermal load |
| Coolant | 50/50 water-glycol, 25 °C inlet, 0.02 to 0.08 kg/s | Sealed liquid cooling circuit; laminar internal flow |
| Total pressure drop | V1 0.98 to 10.37 kPa; V2 0.73 to 7.76 kPa; V3 0.72 to 7.85 kPa | Pump sizing; V1 pressure drop is the highest |
| Pumping power | 0.0136 to 0.779 W | Small relative to the 200 W heat load |
| Dry Pad 1 temperature | V1 46.7 to 50.9 °C; V2 55.7 to 68.4 °C; V3 49.4 to 58.0 °C | Use bonded or foil shim if lower junction temperature is required |
| Dry assembly mass | V1 706.2 g; V2 730.1 g; V3 702.9 g | Launch and mounting load budget |
| Envelope | 196.0 x 152.0 x 19.5 mm | Packaging and clearance check |
| First dry mode | 601.4 to 606.3 Hz | Above the 100 Hz launch stiffness project target |
| Proof pressure modeled | 300 and 600 kPa | Confirm against system MEOP and proof factor |

**Real-world usage.** This cold plate is intended for spacecraft avionics or humanoid compute electronics where a sealed, compact, liquid-cooled thermal path is needed and the unit must survive launch vibration and internal pressure. V1 is the baseline for thermal performance. V3 is a fallback if a pin-fin core is preferred and contact and proof-pressure mitigations are implemented. V2 requires a manifold redesign. The design is solution-verified but not test-validated; benchtop flow and thermal testing, pressure proof testing, and vibration or modal testing are recommended before flight or production release.

### Recommended Next Steps

| Action | Priority | Basis |
|---|---|---|
| Redesign the V2 manifold or exclude V2 from thermal-service candidates | High | Steady reverse flow in 5 to 7 channels; top-2 channels carry 103% to 121% of net flow |
| Specify foil shim, bonded, or clamped lid-to-core interface; keep sealing land clean and dry | High | 33% to 36% dry-to-bonded Pad 1 rise penalty at 0.04 kg/s |
| Confirm MEOP, proof factor, and pressure-vessel classification; run proof-pressure test | High | 0.269/0.538 mm pin opening and partial O-ring unloading at 300/600 kPa; proof factor basis open |
| Run experimental flow, thermal, and vibration validation | High | Current models are solution-verified only; no test data exist |
| Perform unsteady or finer transient CFD for V1 0.04 to 0.08 kg/s | Medium | Residual pseudo-time limit cycles at high inlet Re; pseudo-time averaging used |
| Verify ISO 2768 edition and update drawing note at next revision if needed | Medium | Released drawings cite ISO 2768-mK; standards summaries indicate later editions |
| Evaluate higher heat loads and flow rates with the same verification workflow | Medium | Current study covers 200 W total and 0.02 to 0.08 kg/s |

---

## Limitations and Risks

- **No experimental validation:** no flow, thermal, modal, or proof-pressure test data exist in the project. ASME V&V 20-2009 and ASME V&V 10-2019 validation is not satisfied; results are solution-verified and unvalidated.
- **High-flow steady limit cycle:** V1 0.04, 0.06, 0.08 and V2 0.06 exhibit residual pseudo-time oscillations at inlet-port Re 2317 to 4633 and serpentine U-turns. Reported fields for those cases are averages of the final 80 outer iterations. V1 0.02 and V2 0.08 ran 300 outer iterations with momentum residuals about 2e-5 and 8e-5 of scale. Point-wise velocity uncertainty in high-flow cases is larger than in the converged low-flow cases.
- **Grid sensitivity:** hydraulic grid is 1.0 mm; CHT production grid is 1.0 x 1.0 x 0.5 mm. The fine CHT check at 0.04 kg/s shows Tmax Pad 1 lower by 3.52% to 5.25% and R_th lower by 6.69% to 11.02%; the coarse grid is conservative but is not a formal GCI study.
- **V2 manifold:** locked geometry produces severe maldistribution and steady reverse flow. No CAD redesign was performed.
- **V3 pin bank:** pin-bank Re_d,max is 39.3 to 157.2, fully laminar; no turbulence model and no turbulent mixing benefit are claimed.
- **Proof-pressure model:** linear elastic, frictionless unilateral Z contact, tied bolt patches, no explicit O-ring solid, and a 50 µm penetration tolerance. The proof factor and pressure-vessel classification need confirmation against NASA-STD-5001B and ANSI/AIAA S-080.
- **Contact model:** contact conductance is uniform over the Z = 14 interface; pressure-induced lift-off and temperature-dependent conductance are not in the CHT baseline. Dry-contact results are therefore at risk under pressure.
- **Project gate sources:** the 100 Hz launch stiffness target and 300/600 kPa proof pressures are project inputs; confirm the responsible requirement source.
- **ISO 2768 drawing note:** released Rev B2 sheets cite ISO 2768-mK; published standards summaries indicate the 1989 editions have been superseded. The drawings remain unchanged and the edition should be confirmed before the next drawing revision.
- **Custom solver extensions:** the steady hydraulic, CHT, and FEA drivers are project extensions in AK-Vortex and CrucibleFEA. The straight-duct benchmark and regression tests passed, but no independent commercial CFD or FEA cross-check was performed.
- **No CAD or drawing changes were made in the analysis pass.**

---

## Standards Traceability

This table maps the report sections to the standards and guidance used for structure, data control, verification, and credibility. It is a methodological traceability matrix, not a claim of formal certification. Paywalled standards were used through official scope pages; the ISO 2768 edition status is from secondary summaries and should be confirmed before altering drawings.

| Report section | Must state | Primary standards and sources |
|---|---|---|
| Document status, revision, configuration control | Revision, release status, change history, approval state, data package | ASME Y14.100-2017; ASME Y14.35-2025; ISO 10007:2017; MIL-STD-31000B |
| Summary, decision, and conclusions | Best estimate, credibility, fitness for intended use, where to find backup data | ANSI/NISO Z39.18-2005 (R2010); NASA-STD-7009B |
| Scope, intended use, requirements | What is analyzed and excluded; requirement-to-evidence trace | ISO/IEC/IEEE 15288:2023; NASA/SP-2016-6105 Rev 2; ASME V&V 40-2018 |
| Configuration, geometry, tolerances | Geometry revision, bodies, STEP AP242 files, drawing package, BOM, GD&T, general tolerance edition | MIL-STD-31000B; ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013; ASME Y14.41-2026; ISO 10303-242:2022; ISO 2768-mK audit note |
| CAD model quality | Closed solids, single shell, interference, mass properties, analytic volume cross-check | Engineering QA; verification concept in NASA-STD-7009B and ISO/IEC/IEEE 15288:2023 |
| Assumptions and idealizations | Explicit assumptions, sensitivities, unmodeled physics | NASA-STD-7009B; ASME V&V 10-2019; ASME V&V 20-2009; AIAA G-077-1998 |
| CFD and CHT method | Equations, solver, discretization, fluid properties, boundary conditions, mesh, convergence | ASME V&V 20-2009 (R2021); AIAA G-077-1998; NASA-STD-7009B; NAFEMS CFD guidance |
| CFD verification and grid sensitivity | Mass and energy balances, iterative convergence, grid sensitivity or GCI | ASME V&V 20-2009; Celik et al. 2008; NASA-STD-7009B |
| CFD validation status | Comparison with data or explicit "not validated" statement | ASME V&V 20-2009; AIAA G-077-1998; NASA-STD-7009B |
| FEA method and materials | Idealization, elements, ties, contacts, loads, mass lumping, material allowables | ASME V&V 10-2019; NASA-STD-6016C; MMPDS; NASA-STD-5001B |
| FEA verification and validation | Mesh convergence, equilibrium, reaction checks, analytic checks, validation gap | ASME V&V 10-2019; NASA-STD-7009B; GSFC-STD-7000B; NAFEMS FEA guidance |
| Factors of safety and margins | Factor, allowable, margin of safety, proof factor and classification | NASA-STD-5001B w/Change 3; NASA-STD-6016C; MMPDS; ANSI/AIAA S-080 (open) |
| Uncertainty and sensitivity | Sources, method, quantitative or qualitative estimate, or explicit "none" | NASA-STD-7009B clauses [M&S 28 to 30, 33, 34]; ASME V&V 20-2009; ASME VVUQ 1-2022 |
| Credibility assessment | Capability and results factors, gaps, risk acceptance | NASA-STD-7009B Appendix E; ASME V&V 40-2018 |
| Limitations, risks, caveats | Unmet criteria, violated assumptions, defects, residual risk | NASA-STD-7009B [M&S 32, 39, 49, 51] |
| Traceability, references, appendices | Requirements matrix, file index, data pedigree, glossary | MIL-STD-31000B; ISO 10007:2017; NASA-STD-7009B [M&S 38]; ASME VVUQ 1-2022 |

**Interpretation of the standards mapping.** ASME V&V 20-2009 defines CFD and heat-transfer verification and validation; ASME V&V 10-2019 applies the same credibility logic to solid mechanics; ASME V&V 40-2018 provides risk-informed credibility logic (developed in the medical-device context and used here as general guidance); NASA-STD-7009B is the controlling NASA models-and-simulations credibility standard; NASA-STD-5001B provides structural design and test factors and the margin-of-safety definition. The project does not claim formal compliance or certification.

---

## References

**Standards and government guidance**

1. ANSI/NISO Z39.18-2005 (R2010), *Scientific and Technical Reports: Preparation, Presentation, and Preservation*, National Information Standards Organization. https://www.niso.org/publications/z39.18-2005-r2010
2. ISO/IEC/IEEE 15288:2023, *Systems and software engineering: System life cycle processes*, ISO/IEC/IEEE. https://www.iso.org/standard/81702.html
3. ISO 10007:2017, *Quality management: Guidelines for configuration management*, ISO. https://www.iso.org/standard/10007
4. MIL-STD-31000B, *Technical Data Packages*, U.S. Department of Defense, 2018-10-31. https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=276980
5. ASME Y14.5-2018, *Dimensioning and Tolerancing*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing/2018
6. ASME Y14.100-2017, *Engineering Drawing Practices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-100-engineering-drawing-practices
7. ASME Y14.24-2020, *Types and Applications of Engineering Drawings*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-24-types-applications-engineering-drawings
8. ASME Y14.34-2013, *Associated Lists*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-34-associated-lists
9. ASME Y14.35-2025, *Revision of Engineering Product Definition Datasets and Associated Documents*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-35-revision-engineering-drawings-associated-documents
10. ASME Y14.41-2026, *Digital Product Definition Data Practices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-41-digital-product-definition-data-practices
11. ISO 10303-242:2022, *Industrial automation systems and integration: Product data representation and exchange, Part 242: Managed model-based 3D engineering*, ISO. https://www.iso.org/standard/84667.html
12. ISO 10303-21:2016, *Industrial automation systems and integration: Product data representation and exchange, Part 21: Implementation methods: Clear text encoding of the exchange structure*, ISO. https://www.iso.org/standard/63141.html
13. ASME V&V 20-2009 (R2021), *Standard for Verification and Validation in Computational Fluid Dynamics and Heat Transfer*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-fluid-dynamics-and-heat-transfer
14. AIAA G-077-1998 (2002), *Guide for the Verification and Validation of Computational Fluid Dynamics Simulations*, AIAA. https://doi.org/10.2514/4.472855
15. Celik, I.B., Ghia, U., Roache, P.J., Freitas, C.J., Coleman, H., and Raad, P.E., "Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications," *ASME Journal of Fluids Engineering*, 130(7):078001, 2008. https://doi.org/10.1115/1.2960953
16. ASME V&V 10-2019 (R2025), *Standard for Verification and Validation in Computational Solid Mechanics*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-solid-mechanics
17. ASME V&V 40-2018, *Assessing Credibility of Computational Modeling through Verification and Validation: Application to Medical Devices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/assessing-credibility-of-computational-modeling-through-verification-and-validation-application-to-medical-devices
18. ASME VVUQ 1-2022, *Verification, Validation, and Uncertainty Quantification Terminology in Computational Modeling and Simulation*, ASME. https://www.asme.org/codes-standards/publications-information/verification-validation-uncertainty
19. NASA/SP-2016-6105 Rev 2, *NASA Systems Engineering Handbook*, NASA. https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf
20. NASA-STD-7009B, *Standard for Models and Simulations*, NASA, 2024-03-05. https://standards.nasa.gov/standard/NASA/NASA-STD-7009
21. NASA-HDBK-7009B, *Models and Simulations Handbook*, NASA, 2026-02-03. https://standards.nasa.gov/standard/NASA/NASA-HDBK-7009
22. NASA-STD-5001B w/Change 3, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA, revalidated 2022-10-24. https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf
23. NASA-STD-6016C w/Change 2, *Standard Materials and Processes Requirements for Spacecraft*, NASA. https://standards.nasa.gov/standard/NASA/NASA-STD-6016
24. MMPDS, *Metallic Materials Properties Development and Standardization*, Federal Aviation Administration and participating agencies. https://www.mmpds.org/
25. GSFC-STD-7000B, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, NASA Goddard, 2021-04-28. https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000
26. NAFEMS, *A Designer's Guide to Simulation with Finite Element Analysis*, R0098. https://www.nafems.org/publications/resource_center/r0098/
27. NAFEMS CFD Working Group, *What is System CFD?*, 2020-04-30. https://www.nafems.org/publications/resource_center/wt12/
28. ISO 2768-mK project drawing note; ISO 2768:2026 and ISO 22081:2021 edition transition noted from industry standards summaries and subject to ISO catalogue confirmation. https://www.iso.org/standard/85741.html and https://www.iso.org/standard/7748.html

**Project and technical references**

29. AS568 static face seal gland practice for O-ring sizing and compression.
30. ASM International, *Aluminum 6061-T6 Properties and Heat Treatment*, ASM Handbook.
31. Incropera, F.P. and DeWitt, D.P., *Fundamentals of Heat and Mass Transfer*, Wiley.
32. Shah, R.K. and London, A.L., *Laminar Flow Forced Convection in Ducts*, Academic Press, 1978 (laminar fRe and duct friction reference).
33. Roark, R.J. and Young, W.C., *Formulas for Stress and Strain*, McGraw-Hill (flat-plate deflection bounds).
34. SolidCraft documentation for parametric modeling, topology inspection, interference checking, and STEP export.
35. Project reports: `docs/cfd_fea_report.md` (CFD/FEA methods, tables, plots, and limitations); `docs/variant_comparison.md` (full variant comparison, mass breakdown, and verification evidence); `audit/verification.json` (machine-readable geometry audit).

---

## Reproducibility and Project Structure

### Tech Stack

| Tool | Purpose |
|---|---|
| SolidCraft MCP and desktop app | Parametric solid modeling, fillets, chamfers, booleans, topology and interference checks, STEP export |
| SolidCraft CLI | Headless scripted rebuild, metric verification, and matched screenshot rendering |
| JSON command scripts | Reproducible feature history for master and all variants |
| Markdown and JSON | Study documentation, comparison tables, and machine-readable audit summary |
| AK-Vortex | Steady incompressible SIMPLE hydraulics, steady CHT, and legacy LBM internal-flow development path |
| CrucibleFEA | 3D T10 modal, tie and contact, proof-pressure static FEA, and reaction-equilibrium checks |

### Reproducing the Build and Analysis

```bash
# Rebuild CAD and verify geometry
scripts/rebuild_all.sh
scripts/check_build_metrics.py

# Build the 3-sheet Rev B2 drawing package
python3 scripts/drawings/build_drawings.py --sheet all

# Reproduce the second-pass steady hydraulic sweep (baseline then production)
analysis/scripts/run_all_steady.sh
python3 analysis/scripts/process_flow.py

# Regenerate CHT configs and run the 72-case CHT sweep plus the fine-grid checks
python3 analysis/scripts/generate_cht_configs.py
analysis/scripts/run_all_cht.sh

# Build plots, sanity checks, and the report
python3 analysis/scripts/analyze_and_plot.py
python3 analysis/scripts/build_report.py

# Render the studio portfolio suite (Blender with Cycles, cwebp available)
blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot all
```

Analysis inputs live under `analysis/cases/`; intermediate snapshots and solver logs live under the ignored `analysis/work/` tree; committed result JSON files live under `analysis/results/`. `AK-Vortex` and `CrucibleFEA` provide the solver and FEA drivers; `FEA_ColdPlate modal` and `FEA_ColdPlate proof` regenerate the modal and proof results. Unit tests: `cargo test --release --workspace` in AK-Vortex and `./build/FEA_Tests` in CrucibleFEA. Generated scratch trees (`analysis/work/`, `build/`, and `renders/cold_plate/_previews/`) are ignored and safe to delete; the scripts recreate them on demand.

### Project Structure

```text
avionics-liquid-cold-plate/
├── AGENTS.md
├── README.md
├── coldplate_master.sc
├── analysis/
│   ├── cases/                  steady_*.json, steady_prod_*.json, cht_*.json, cht_fine_*.json
│   ├── scripts/                process_flow.py, generate_cht_configs.py, analyze_and_plot.py, build_report.py
│   ├── results/                flow/, cfd/, cfd_fine/, fea/, sanity_checks.json
│   └── plots/                  01 through 09 analysis figures
├── audit/
│   └── verification.json       machine-readable geometry audit
├── docs/
│   ├── variant_comparison.md   full variant comparison and geometry evidence
│   └── cfd_fea_report.md       full CFD/FEA methods, tables, plots, and limitations
├── drawings/
│   ├── CP-101-ASSY_revB2.*     assembly sheet (scdwg, pdf, png)
│   ├── CP-101-001_revB2.*      base sheet (scdwg, pdf, png)
│   ├── CP-101-002_revB2.*      lid sheet (scdwg, pdf, png)
│   ├── coldplate_v3_drawing_package_revB2.pdf
│   └── archive/revB/           prior Rev B package
├── exports/
│   ├── coldplate_v1_serpentine/
│   ├── coldplate_v2_parallel/
│   └── coldplate_v3_pinfin/    assembly, fluid, and cht_full STEP per variant
├── screenshots/
│   ├── coldplate_v1_serpentine/
│   ├── coldplate_v2_parallel/
│   └── coldplate_v3_pinfin/
├── renders/
│   └── cold_plate/             studio portfolio PNG and WebP set, manifest.json, and render README
├── scripts/
│   ├── build_master_*.json     master feature scripts
│   ├── variant_v*.json         variant core scripts
│   ├── build_fluid_domain.json
│   ├── generate_core_scripts.py
│   ├── rebuild_all.sh
│   ├── check_build_metrics.py
│   ├── drawings/build_drawings.py
│   ├── studio_base.py          reusable Blender studio and material framework
│   ├── render_cold_plate.py    portfolio render suite
│   └── screenshots/            visibility scripts
└── variants/
    ├── coldplate_v1_serpentine.sc
    ├── coldplate_v2_parallel.sc
    └── coldplate_v3_pinfin.sc
```

---

## Documentation

| Document | Contents |
|---|---|
| `docs/cfd_fea_report.md` | Full CFD/FEA methods, assumptions, results, plots, verification evidence, and limitations |
| `docs/variant_comparison.md` | Full variant comparison, mass breakdown, verification evidence, and modeling decisions |
| `audit/verification.json` | Machine-readable Rev B body volumes, surface counts, topology summaries, and check status |
| `drawings/` | Released Rev B2 3-sheet ASME Y14.5-2018 A3 drawing package: native `.scdwg`, vector PDF, and 300 DPI PNG per sheet plus combined PDF, with prior Rev B drawings archived |
| `renders/cold_plate/` | Headless Blender Cycles studio portfolio set: 9 PNG renders with WebP copies, `manifest.json`, and render settings README |
| `AGENTS.md` | Quick commands, conventions, project map, and phase status |
| `README.md` | Primary engineering report: visual overview, product breakdown, configuration and manufacturing summary, CFD/FEA results, design implications, verification, standards traceability, references, and appendices |

---

## Appendices

<details>
<summary>Appendix A: CAD Build Breakdown (detailed)</summary>

### CAD Build Breakdown

The model was built in SolidCraft in three staged batches, then branched into three variants. Every feature is named and every driving dimension is stored as a named parameter.

#### Batch 1: Master Outer Shell and Lid

| Step | Features Built | Result |
|---|---|---|
| 1. Parameters | 31 required named parameters plus derived helpers | Parametric envelope, cavity, seal, hole pattern, and core controls |
| 2. Base blank | Rounded rectangle 160 x 120 mm, R8, extruded 14 mm | `coldplate_base` main body |
| 3. Lugs | Four 16 mm ears, R8 tips at Y = +/-76, R2 vertical root blends | Four Y-edge mounting ears with M5 holes |
| 4. Port bosses | Inlet on -X at Y = -35, outlet on +X at Y = +35, R1 base fillets, 1.0 mm tip chamfers | Two Z-flow side-entry ports |
| 5. Base cuts | R2.5 cavity pocket, two Ø6 port bores, O-ring gland with R0.4 root fillets, 12 M4 blind holes, 4 M5 lug holes | Machined base with empty cavity |
| 6. Lid | 4 mm cover at Z = 14 to 18, 12 M4 clearance holes, two R3 pads, 8 M3 blind holes | Sealed lid with asymmetric thermal pads |
| 7. O-ring | 1.80 x 1.35 mm compressed stadium swept around the gland centerline | Zero-overlap seal body tangent to groove floor and lid underside |

#### Batch 2: Finishing Edge Breaks

| Edge Group | Chamfer | Kept Sharp |
|---|---|---|
| Lid top outer perimeter, Z = 18 | 0.6 mm | All edges at the Z = 14 mating seam |
| Base bottom outer perimeter, Z = 0 | 0.6 mm | Bolt and port hole rims |
| Four lug top rims, Z = 8 | 0.6 mm | O-ring sealing land |
| Both pad top rims, Z = 19.5 | 0.6 mm | Internal fluid channel edges |

#### Batch 3: Variant Cores and Conformal Fluid Domains

For each variant, only the cavity core and `fluid_domain` were changed:

- V1 adds six 2 mm serpentine baffles with R1 tips at alternating X ends, creating seven 10 mm flow passes and 10 mm U-turns.
- V2 adds eleven 2 mm longitudinal fins with R1 ends from X = -49 to +49, creating twelve 5 mm channels and 12 mm headers at both ends.
- V3 adds 98 Ø4 mm vertical pins in a staggered array across X = -48.0 to +48.0, including two outer columns of 8 pins at X = +/-48, retaining 11.0 mm headers and a minimum fluid gap of 5.43 mm.
- The conformal fluid body is created as a 122 x 82 x 11 mm R2.5 cavity block plus two Ø6 mm port stalks, then cut by the finished base body. This produces a single watertight fluid solid with exact core cutouts.

#### Parametric and Rebuild System

| Script | Purpose |
|---|---|
| `scripts/build_master_01_base_solid.json` | Parameters, base blank, lugs, bosses, root fillets, tip chamfers |
| `scripts/build_master_02_base_cuts.json` | Cavity, port bores, O-ring gland, base and lug holes |
| `scripts/build_master_03_lid.json` | Lid, M4 clearance holes, pads, M3 holes, base and lid colors |
| `scripts/build_master_04_oring.json` | O-ring body and stadium section rounds |
| `scripts/finish_master_05_chamfers.json` | Finishing chamfers |
| `scripts/variant_v1_01_core.json` | Serpentine baffles |
| `scripts/variant_v2_01_core.json` | Parallel fins, generated by `scripts/generate_core_scripts.py` |
| `scripts/variant_v3_01_core.json` | 98 pin fins, generated by `scripts/generate_core_scripts.py` |
| `scripts/drawings/build_drawings.py` | Builds and exports the 3-sheet Rev B2 drawing package, native `.scdwg` files, vector PDFs, 300 DPI PNGs, and combined package PDF |
| `scripts/build_fluid_domain.json` | Shared conformal fluid body build |
| `scripts/rebuild_all.sh` | Headless rebuild of master and all variants |
| `scripts/check_build_metrics.py` | Volume, closed-solid, timeline, and bounding-box checks |

Running `scripts/rebuild_all.sh` rebuilds every model from scratch and prints `REBUILD CHECK: PASS`. The saved `.sc` files in the project match the scripted rebuild to within 0.02 mm³ per body.

</details>

<details>
<summary>Appendix B: Rev B2 Drawing Drafting Cleanup and File Verification (detailed)</summary>

#### Rev B2 Drafting Cleanup

- All sheets: Document status changed from `RELEASED` to `FOR MFG`; Revision set to `Rev B2`. Sheets 2 and 3 carry the general note `ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018.`
- Sheet 1 (`CP-101-ASSY`): separated the left `35.0` from `152.0` and the right `35.0` from `120.0`; moved Section A-A `8.0` clear of `Ø6.00` and lowered the assembly notes; replaced the pad-edge center leaders with center marks at (-26.0, 0.0) and (+34.0, 0.0); updated Assembly Note 7 to read: `KEEP O-RING SEALING LAND CLEAN AND DRY. BOLTED PIN-TO-LID CONTACT IS DRY METAL-TO-METAL (OPTIONAL DIE-CUT FOIL SHIM ON PIN TIPS ONLY; DO NOT APPLY THERMAL GREASE TO WETTED SURFACES OR SEALING LAND).`
- Sheet 2 (`CP-101-001`): consolidated duplicate hole callouts into a single top-right lug callout `2X Ø5.5 THRU (REMAINING 2 LUGS, 4X TOTAL ON [128.0] x [136.0] BASIC PATTERN, R8.0 TIPS, R2.0 ROOT BLENDS)` with `Position Ø0.25 (M) | A | B | C` and a single top-right M4 callout `12X M4 X 0.7 - 6H X 9.0 DP (Ø3.3 TAP DRILL) ON [144.0] x [104.0] BASIC PATTERN, [36.0] PITCH` with `Position Ø0.20 (M) | A | B | C`, removing the duplicate `4X Ø5.5 THRU ON 128.0 x 136.0` and `12X Ø3.3 TAP` callouts. Datum B remains `Perpendicularity Ø0.05 | A` and Datum C is `Position Ø0.05 | A | B` (not `| A | C`). Added a labeled circular `DETAIL C` callout boundary around the left inlet wall and O-ring gland on Section B-B, pulled `Ø12.00` left into clear whitespace, and rerouted the `98X Profile 0.05 | A` leader to the rightmost pin at X = +48.0.
- Sheet 3 (`CP-101-002`): removed the over-constraining `1.5` height dimension; `4.0` and `5.5` are dimensioned from Datum A. Consolidated `8X Ø2.5 TAP DRILL` and `8X M3 X 0.5 - 6H X 3.5 DP` into one callout with `Position Ø0.15 (M) | A | B | C` stacked beneath it. Datums B and C remain the -X and -Y plate edges with Perpendicularity `0.05 | A`, so they do not conflict with `12X Ø4.5 THRU` and the clearance hole count remains 12X. PAD 1 and PAD 2 notes and the Flatness `0.015` / Parallelism `0.025 | A` frames were visually verified as unclipped and attached via leaders.

#### Drawing Package Files

| Drawing | Native File | Vector PDF | 300 DPI PNG |
|---|---|---|---|
| Sheet 1, `CP-101-ASSY` | `drawings/CP-101-ASSY_revB2.scdwg` | `drawings/CP-101-ASSY_revB2.pdf` | `drawings/CP-101-ASSY_revB2.png` |
| Sheet 2, `CP-101-001` | `drawings/CP-101-001_revB2.scdwg` | `drawings/CP-101-001_revB2.pdf` | `drawings/CP-101-001_revB2.png` |
| Sheet 3, `CP-101-002` | `drawings/CP-101-002_revB2.scdwg` | `drawings/CP-101-002_revB2.pdf` | `drawings/CP-101-002_revB2.png` |
| Combined package | n/a | `drawings/coldplate_v3_drawing_package_revB2.pdf` | n/a |

Each sheet was checked with `solidcraft-cli check`; only intentional dimension text overrides are reported. Each `.scdwg` was reopened and re-exported to confirm the relative link to `variants/coldplate_v3_pinfin.sc` resolves. All three 300 DPI PNGs were visually inspected before merging the vector PDFs in sheet order.

</details>

<details>
<summary>Appendix C: Screenshot Definitions</summary>

### Screenshot Definitions

All matched screenshots are 1600 x 1200 PNG, captured with the same camera definitions for every variant.

- `screenshots/<variant>/<variant>_iso_assembled.png`: external 3/4 view. `fluid_domain` hidden. Shows raised pads, 12 M4 clearance holes, 4 M5 lug holes, lugs, and both Z-flow bosses.
- `screenshots/<variant>/<variant>_open_top_iso.png`: lid and fluid hidden. Shows the internal core and the O-ring seated in the gland.
- `screenshots/<variant>/<variant>_section_xz.png`: XZ section at Y = -35 mm through the inlet bore, keeping the +Y side. Shows the port-to-cavity entry, O-ring gland cross-sections, and the Z = 14.0 mating plane.
- `screenshots/<variant>/<variant>_fluid_domain_iso.png`: fluid body isolated. Shows inlet and outlet stalks, core cutouts, and absence of any O-ring leakage volume.

The three assembled screenshots are byte-identical, confirming that the outer envelope, materials, visibility, and camera are identical across V1, V2, and V3.

</details>

<details>
<summary>Appendix D: Symbols and Abbreviations</summary>

| Symbol or term | Meaning |
|---|---|
| `CHT` | Conjugate heat transfer |
| `CFD` | Computational fluid dynamics |
| `FEA` | Finite element analysis |
| `GD&T` | Geometric dimensioning and tolerancing |
| `TIM` | Thermal interface material |
| `STEP` | Standard for the exchange of product model data (ISO 10303) |
| `dP` | Pressure drop |
| `K_eff` | Effective resistance coefficient, `dP / (0.5 rho v_port^2)` |
| `R_th` | Overall thermal resistance, `(Tmax Pad 1 - T_in) / 200 W` |
| `dT` | Temperature rise above the 25 °C coolant inlet |
| `FoS` | Factor of safety |
| `Re` | Reynolds number |
| `Re_d,max` | Pin-bank Reynolds number at the minimum open inter-pin area |
| `Re_d,open` | Pin-bank Reynolds number based on the open header or cavity area |
| `GCI` | Grid convergence index |
| `M&S` | Models and simulations |

</details>
