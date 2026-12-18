# Compact Spacecraft Avionics Liquid Cold Plate

A parametric, four-body liquid cold plate assembly modeled in SolidCraft for spacecraft avionics and humanoid compute thermal management. The plate uses an opposite-corner Z-flow architecture with an O-ring sealed lid, raised electronics thermal pads, Y-edge mounting lugs, and three interchangeable internal cores for Conjugate Heat Transfer (CHT) CFD and launch modal FEA comparison. Revision B locks the 3D geometry; Revision B2 is the released drafting cleanup of the three-sheet ASME Y14.5-2018 A3 drawing package.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-Parametric_CAD-2F6F8F?style=flat-square" />
  <img src="https://img.shields.io/badge/ASME_Y14.5-2018-1F883D?style=flat-square" />
  <img src="https://img.shields.io/badge/ISO_2768-mK_General_Tolerances-8250DF?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-3_Exports-555555?style=flat-square" />
  <img src="https://img.shields.io/badge/CHT_CFD-Fluid_Domain-18A6B8?style=flat-square" />
  <img src="https://img.shields.io/badge/Modal_FEA-Study_Ready-6C757D?style=flat-square" />
</p>

---

## Visual Overview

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

---

## Contents

1. [Project Summary](#project-summary)
2. [Product Breakdown](#product-breakdown)
3. [Drawing Package (Rev B2)](#drawing-package-rev-b2)
4. [CAD Build Breakdown](#cad-build-breakdown)
5. [Variant Breakdown](#variant-breakdown)
6. [Bill of Materials](#bill-of-materials)
7. [Design and Manufacturing Notes](#design-and-manufacturing-notes)
8. [Screenshot Definitions](#screenshot-definitions)
9. [Verification and Study Hand-Off](#verification-and-study-hand-off)
10. [Tech Stack](#tech-stack)
11. [Project Structure](#project-structure)
12. [Reproducing the Build](#reproducing-the-build)
13. [Documentation](#documentation)
14. [References](#references)

---

## Project Summary

This project is a compact liquid cold plate for high-power spacecraft avionics or humanoid compute modules. A 150 W primary FPGA or compute zone and a 50 W secondary power converter zone mount to two raised pads on the lid. Heat spreads through the 6061-T6 aluminum lid into a sealed coolant cavity in the base, where internal baffles, fins, or pins increase wetted area and control the flow path.

Coolant enters through a Ø6 mm bore in the -X port boss at Y = -35 mm, Z = 7.25 mm, passes through the internal core, and exits through a matching bore in the +X port boss at Y = +35 mm. A continuous rounded-rectangle O-ring gland surrounds the cavity on the top face of the base. The lid underside is flat and mates flush at Z = 14.0 mm, compressing the O-ring and closing the core passages.

The assembly is fully parametric. The 31 specified driving dimensions plus derived helpers are named parameters in SolidCraft, and the checked-in command scripts can rebuild the master and all three variants. Each variant contains exactly four solid bodies: `coldplate_base`, `coldplate_lid`, `oring_seal`, and a conformal `fluid_domain`. The fluid body is built by subtracting the finished base from the cavity and port-stalk union, so it matches the active core exactly and excludes the O-ring groove.

This project is a Revision B 3D CAD, verification, and drawing package. The 3D geometry is locked and released for CHT CFD meshing from the fluid STEP files and modal FEA from the full assembly STEP files. The V3 pin-fin assembly, base, and lid are documented in a 3-sheet ASME Y14.5-2018 A3 drawing package under `drawings/`. Revision B2 is the released drafting cleanup of that package: the 3D CAD geometry is unchanged, while the three sheets carry `FOR MFG` status and `Rev B2` in the title block.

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
| V3 pin-fin core | 98 Ø4.0 pins on a staggered grid, X = -48.0 to +48.0, 11.0 mm headers |
| Primary pad | 52.0 x 52.0 mm at (-26, 0), R3 corners, 4 M3 holes |
| Secondary pad | 34.0 x 52.0 mm at (+34, 0), R3 corners, 4 M3 holes |
| Port bosses | Ø12.0 mm, 18.0 mm protrusion, 1.0 mm tip chamfer, R1.0 base fillet |
| Port bores | Ø6.0 mm at Y = -35, Z = 7.25 inlet and Y = +35, Z = 7.25 outlet centerline |
| Mounting lugs | 4 ears at (+/-64, +/-68), 16 mm wide, R8 tip to Y = +/-76, 8.0 mm tall, M5 clearance |
| Base M4 holes | 12 places at X = +/-72, Y = +/-52 and Y = 0, Ø3.3 x 9.0 mm blind |
| O-ring gland | 2.4 mm wide x 1.35 mm deep, 0.30 mm radial clearance per side, R0.4 root fillets |
| Overall bbox | 196.0 x 152.0 x 19.5 mm |

---

## Drawing Package (Rev B2)

Three standalone ISO A3 landscape sheets follow ASME Y14.5-2018, ISO 2768-mK, and third-angle projection. The Rev B2 release sets Document status to `FOR MFG` and Revision to `Rev B2`, matching the unsigned `Approved by: N/A` title block. Each sheet is saved as a native SolidCraft `.scdwg` that references `variants/coldplate_v3_pinfin.sc`, together with a vector PDF and a 300 DPI PNG. The combined package PDF is `drawings/coldplate_v3_drawing_package_revB2.pdf`. The prior Rev B outputs are retained under `drawings/archive/revB/`.

| Sheet | Drawing | Title | Sheet Contents |
|---|---|---|---|
| 1/3 | `CP-101-ASSY` | AVIONICS COLD PLATE ASSY | Top view 0.75:1, Section A-A 1:1 at Y = -35.0, iso 0.6:1, balloons 1/2/3, BOM, assembly notes |
| 2/3 | `CP-101-001` | COLDPLATE BASE | Top view 0.75:1, Section B-B 1:1 at Y = -35.0, circular Detail C callout and 3:1 detail, full dimensions and GD&T |
| 3/3 | `CP-101-002` | COLDPLATE LID | Top view 0.75:1, Section D-D 1.5:1 at Y = +21.0, iso 0.5:1, plate-edge datums, pad GD&T, manufacturing notes |

Files per sheet: `drawings/<ID>_revB2.scdwg`, `drawings/<ID>_revB2.pdf`, `drawings/<ID>_revB2.png`. Build and export all three with `python3 scripts/drawings/build_drawings.py --sheet all`.

### Rev B2 Drafting Cleanup

- All sheets: Document status changed from `RELEASED` to `FOR MFG`; Revision set to `Rev B2`. Sheets 2 and 3 carry the general note `ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018.`
- Sheet 1 (`CP-101-ASSY`): separated the left `35.0` from `152.0` and the right `35.0` from `120.0`; moved Section A-A `8.0` clear of `Ø6.00` and lowered the assembly notes; replaced the pad-edge center leaders with center marks at (-26.0, 0.0) and (+34.0, 0.0); updated Assembly Note 7 to read: `KEEP O-RING SEALING LAND CLEAN AND DRY. BOLTED PIN-TO-LID CONTACT IS DRY METAL-TO-METAL (OPTIONAL DIE-CUT FOIL SHIM ON PIN TIPS ONLY; DO NOT APPLY THERMAL GREASE TO WETTED SURFACES OR SEALING LAND).`
- Sheet 2 (`CP-101-001`): consolidated duplicate hole callouts into a single top-right lug callout `2X Ø5.5 THRU (REMAINING 2 LUGS, 4X TOTAL ON [128.0] x [136.0] BASIC PATTERN, R8.0 TIPS, R2.0 ROOT BLENDS)` with `Position Ø0.25 (M) | A | B | C` and a single top-right M4 callout `12X M4 X 0.7 - 6H X 9.0 DP (Ø3.3 TAP DRILL) ON [144.0] x [104.0] BASIC PATTERN, [36.0] PITCH` with `Position Ø0.20 (M) | A | B | C`, removing the duplicate `4X Ø5.5 THRU ON 128.0 x 136.0` and `12X Ø3.3 TAP` callouts. Datum B remains `Perpendicularity Ø0.05 | A` and Datum C is `Position Ø0.05 | A | B` (not `| A | C`). Added a labeled circular `DETAIL C` callout boundary around the left inlet wall and O-ring gland on Section B-B, pulled `Ø12.00` left into clear whitespace, and rerouted the `98X Profile 0.05 | A` leader to the rightmost pin at X = +48.0.
- Sheet 3 (`CP-101-002`): removed the over-constraining `1.5` height dimension; `4.0` and `5.5` are dimensioned from Datum A. Consolidated `8X Ø2.5 TAP DRILL` and `8X M3 X 0.5 - 6H X 3.5 DP` into one callout with `Position Ø0.15 (M) | A | B | C` stacked beneath it. Datums B and C remain the -X and -Y plate edges with Perpendicularity `0.05 | A`, so they do not conflict with `12X Ø4.5 THRU` and the clearance hole count remains 12X. PAD 1 and PAD 2 notes and the Flatness `0.015` / Parallelism `0.025 | A` frames were visually verified as unclipped and attached via leaders.

### Drawing Package Files

| Drawing | Native File | Vector PDF | 300 DPI PNG |
|---|---|---|---|
| Sheet 1, `CP-101-ASSY` | `drawings/CP-101-ASSY_revB2.scdwg` | `drawings/CP-101-ASSY_revB2.pdf` | `drawings/CP-101-ASSY_revB2.png` |
| Sheet 2, `CP-101-001` | `drawings/CP-101-001_revB2.scdwg` | `drawings/CP-101-001_revB2.pdf` | `drawings/CP-101-001_revB2.png` |
| Sheet 3, `CP-101-002` | `drawings/CP-101-002_revB2.scdwg` | `drawings/CP-101-002_revB2.pdf` | `drawings/CP-101-002_revB2.png` |
| Combined package | n/a | `drawings/coldplate_v3_drawing_package_revB2.pdf` | n/a |

Each sheet was checked with `solidcraft-cli check`; only intentional dimension text overrides are reported. Each `.scdwg` was reopened and re-exported to confirm the relative link to `variants/coldplate_v3_pinfin.sc` resolves. All three 300 DPI PNGs were visually inspected before merging the vector PDFs in sheet order.

---

## CAD Build Breakdown

The model was built in SolidCraft in three staged batches, then branched into three variants. Every feature is named and every driving dimension is stored as a named parameter.

### Batch 1: Master Outer Shell and Lid

| Step | Features Built | Result |
|---|---|---|
| 1. Parameters | 31 required named parameters plus derived helpers | Parametric envelope, cavity, seal, hole pattern, and core controls |
| 2. Base blank | Rounded rectangle 160 x 120 mm, R8, extruded 14 mm | `coldplate_base` main body |
| 3. Lugs | Four 16 mm ears, R8 tips at Y = +/-76, R2 vertical root blends | Four Y-edge mounting ears with M5 holes |
| 4. Port bosses | Inlet on -X at Y = -35, outlet on +X at Y = +35, R1 base fillets, 1.0 mm tip chamfers | Two Z-flow side-entry ports |
| 5. Base cuts | R2.5 cavity pocket, two Ø6 port bores, O-ring gland with R0.4 root fillets, 12 M4 blind holes, 4 M5 lug holes | Machined base with empty cavity |
| 6. Lid | 4 mm cover at Z = 14 to 18, 12 M4 clearance holes, two R3 pads, 8 M3 blind holes | Sealed lid with asymmetric thermal pads |
| 7. O-ring | 1.80 x 1.35 mm compressed stadium swept around the gland centerline | Zero-overlap seal body tangent to groove floor and lid underside |

### Batch 2: Finishing Edge Breaks

| Edge Group | Chamfer | Kept Sharp |
|---|---|---|
| Lid top outer perimeter, Z = 18 | 0.6 mm | All edges at the Z = 14 mating seam |
| Base bottom outer perimeter, Z = 0 | 0.6 mm | Bolt and port hole rims |
| Four lug top rims, Z = 8 | 0.6 mm | O-ring sealing land |
| Both pad top rims, Z = 19.5 | 0.6 mm | Internal fluid channel edges |

### Batch 3: Variant Cores and Conformal Fluid Domains

For each variant, only the cavity core and `fluid_domain` were changed:

- V1 adds six 2 mm serpentine baffles with R1 tips at alternating X ends, creating seven 10 mm flow passes and 10 mm U-turns.
- V2 adds eleven 2 mm longitudinal fins with R1 ends from X = -49 to +49, creating twelve 5 mm channels and 12 mm headers at both ends.
- V3 adds 98 Ø4 mm vertical pins in a staggered array across X = -48.0 to +48.0, including two outer columns of 8 pins at X = +/-48, retaining 11.0 mm headers and a minimum fluid gap of 5.43 mm.
- The conformal fluid body is created as a 122 x 82 x 11 mm R2.5 cavity block plus two Ø6 mm port stalks, then cut by the finished base body. This produces a single watertight fluid solid with exact core cutouts.

### Parametric and Rebuild System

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

---

## Variant Breakdown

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

Dry assembly mass uses 2700 kg/m³ for 6061-T6 aluminum and 1300 kg/m³ for the EPDM/Viton O-ring. Wetted area is the measured `fluid_domain` surface area minus the two circular port end caps at X = +/-98.

---

## Bill of Materials

| # | Body or Medium | Material | Density | Qty | Manufacturing or Source | Notes |
|---|---|---|---|---:|---|---|
| 1 | `coldplate_base` | 6061-T6 aluminum | 2700 kg/m³ | 1 | CNC milling, 3-axis with bore and groove operations | Integral lugs, bosses, O-ring gland, and internal core |
| 2 | `coldplate_lid` | 6061-T6 aluminum | 2700 kg/m³ | 1 | CNC milling | Two raised thermal pads and 12 M4 clearance holes |
| 3 | `oring_seal` | EPDM or Viton elastomer | 1300 kg/m³ | 1 | Molded O-ring, compressed stadium representation | 1.80 x 1.35 mm section, 0.30 mm radial clearance per side |
| 4 | `fluid_domain` | 50/50 water-glycol | 1065 kg/m³ | 1 | CFD volume, not a manufactured part | Conformal to cavity, port bores, and active core |
| 5 | M4 lid screws | Not modeled as solids | n/a | 12 | Purchased fasteners, optional for future assembly release | Represented by Ø3.3 base tapped holes and Ø4.5 lid clearance holes |
| 6 | M5 mounting screws | Not modeled as solids | n/a | 4 | Purchased fasteners, optional for future assembly release | Represented by Ø5.5 lug clearance holes |

No separate M4 or M5 bolt solids are included in the four-body study model. This follows the study specification and avoids adding fastener parts to the CHT and modal FEA body set.

---

## Design and Manufacturing Notes

### Material Selection

| Part | Material | Why This Material |
|---|---|---|
| Base | 6061-T6 aluminum | High thermal conductivity, good CNC machinability, proven aerospace and avionics heritage, suitable for sealed liquid cooling channels |
| Lid | 6061-T6 aluminum | Matches base thermal expansion, spreads heat from the two electronics pads, and provides a flat mating underside for the O-ring |
| O-ring | EPDM or Viton | EPDM for water-glycol compatibility; Viton for higher temperature margin. Compressed stadium cross-section represents installed seal height |
| Coolant | 50/50 water-glycol | Common spacecraft and avionics coolant with corrosion inhibition and freeze protection |

### Manufacturing Plan

| Feature | Process | Notes |
|---|---|---|
| Main plate, lugs, bosses | CNC milling from 6061-T6 plate | 0.6 mm edge breaks on exposed outer edges; vertical corner radii R8 and lug root blends R2 |
| Cavity and core | CNC pocketing and profiling | 11 mm deep cavity; 2 mm baffles or fins, or 4 mm pins; all cores integral to base |
| O-ring gland | CNC slot milling | 2.4 mm wide x 1.35 mm deep, R0.4 bottom root fillets; 0.30 mm radial seal clearance per side |
| Port bores | CNC drilling and boring | Ø6 mm through boss and side wall into cavity; port boss tip chamfer 1.0 mm |
| Lid | CNC milling | Flat underside at Z = 14.0; 0.6 mm top edge break, pad top edge breaks, and M4 and M3 hole drilling |
| Finishing | Tumbled or hand-deburred | Keep internal fluid edges sharp for clean conformal fluid extraction and predictable CFD geometry |

### Seal and Port Design

The O-ring centerline is a rounded rectangle at X = +/-65.5 mm, Y = +/-45.5 mm, with R6.0 corners. The groove spans 2.4 mm in plan and 1.35 mm in depth. The 1.80 x 1.35 mm stadium seal is centered in the groove with 0.30 mm clearance to each side. The seal body touches the groove floor at Z = 12.65 mm and the lid underside at Z = 14.0 mm with zero volume overlap.

The inlet port is on the -X face at Y = -35 mm. The outlet port is on the +X face at Y = +35 mm. Both bores are at Z = 7.25 mm, so the fluid enters near the lower side of the cavity and leaves from the opposite corner. The bore centerline clears the O-ring gland bottom by 2.4 mm in Z, and the port opening feeds the open pass or header region without baffle collision.

### Bolted Lid-to-Fin TIM Interface

The lid is bolted to the base by 12 M4 screws torqued to 2.2 Nm in a cross-pattern sequence. For the V3 pin-fin assembly, apply a thin layer of thermal interface material (TIM) at the bolted lid-to-fin contact surfaces, meaning the 98 pin tops and the cavity perimeter land, before final lid torque. The TIM reduces contact resistance between the aluminum lid and the integral pin-fin core while the O-ring seals the coolant cavity. Keep the O-ring gland and sealing land free of TIM. This bolted lid-to-fin TIM note also appears in the Sheet 1 assembly notes of the drawing package.

---

## Screenshot Definitions

All matched screenshots are 1600 x 1200 PNG, captured with the same camera definitions for every variant.

- `screenshots/<variant>/<variant>_iso_assembled.png`: external 3/4 view. `fluid_domain` hidden. Shows raised pads, 12 M4 clearance holes, 4 M5 lug holes, lugs, and both Z-flow bosses.
- `screenshots/<variant>/<variant>_open_top_iso.png`: lid and fluid hidden. Shows the internal core and the O-ring seated in the gland.
- `screenshots/<variant>/<variant>_section_xz.png`: XZ section at Y = -35 mm through the inlet bore, keeping the +Y side. Shows the port-to-cavity entry, O-ring gland cross-sections, and the Z = 14.0 mating plane.
- `screenshots/<variant>/<variant>_fluid_domain_iso.png`: fluid body isolated. Shows inlet and outlet stalks, core cutouts, and absence of any O-ring leakage volume.

The three assembled screenshots are byte-identical, confirming that the outer envelope, materials, visibility, and camera are identical across V1, V2, and V3.

---

## Verification and Study Hand-Off

### Geometry Checks

| Check | Result |
|---|---|
| Watertight bodies | PASS for all 4 bodies in all 3 variants |
| Single connected fluid body | PASS for all 3 variants, one closed shell each |
| Pairwise solid volume interference | PASS, 0 interferences across all 6 body pairs per variant |
| O-ring volume overlap | PASS, 0 overlap against base and lid |
| O-ring groove excluded from fluid | PASS, fluid bbox limited to cavity and port stalks, no toroidal fluid volume |
| Core volume against analytic hand calculation | PASS, within 0.001 mm³ for all three cores |
| Finishing chamfer scope | PASS, Z = 14 seam, hole rims, sealing land, and internal edges remain sharp |
| Rev B rebuild check | PASS, `REBUILD CHECK: PASS`, 4 of 4 watertight solids per variant, one connected fluid body, 0 interferences across all 6 pairs, base plus fluid volume spread within 0.01 cm³ across variants |
| Rev B2 drawing package | PASS, 3 standalone A3 sheets CP-101-ASSY, CP-101-001, CP-101-002; vector PDF and 300 DPI PNG per sheet plus combined PDF; `drawing.check` reports only intentional overridden dimensions |

### Study File Matrix

| File | Bodies | Intended Use |
|---|---|---|
| `exports/<variant>/<variant>_assembly.step` | `coldplate_base`, `coldplate_lid`, `oring_seal` | Modal FEA of dry mechanical assembly, CAD review, mass properties |
| `exports/<variant>/<variant>_fluid.step` | `fluid_domain` | CHT CFD fluid volume meshing and wetted-surface extraction |
| `exports/<variant>/<variant>_cht_full.step` | All 4 bodies in one coordinate frame | Coupled CHT setup, conjugate interface mapping, full assembly review |

All STEP files keep the same coordinate system as the SolidCraft models. X is plate length, Y is plate width, Z is upward from the base bottom at Z = 0.

### Suggested Study Metrics

| Study | Quantity | V1 Serpentine | V2 Parallel | V3 Pin-Fin |
|---|---|---|---|---|
| CHT CFD | Fluid volume (cm³) | 97.322 | 88.465 | 98.531 |
| CHT CFD | Wetted area (cm²) | 378.209 | 454.755 | 368.599 |
| CHT CFD | Coolant mass (g) | 103.648 | 94.215 | 104.935 |
| Thermal | Qualitative trade | Long single path, high pressure drop | Short parallel paths, lower pressure drop | High surface area, distributed mixing |
| Modal FEA | Base volume (cm³) | 178.918 | 187.774 | 177.709 |
| Modal FEA | Dry assembly mass (g) | 706.168 | 730.081 | 702.904 |

---

## CFD and FEA Study (AK-Vortex + CrucibleFEA)

Revision B CAD geometry was analysed with extended AK-Vortex (3D LBM internal flow, time averaging, and steady conjugate heat transfer) and extended CrucibleFEA (lumped point masses, penalty ties, 3D T6 interface projection, modal and proof-pressure drivers). Full methods, tables, sanity checks, and limitations are in [`docs/cfd_fea_report.md`](docs/cfd_fea_report.md).

Key results at 0.02, 0.04, 0.06 and 0.08 kg/s (dry bolted lid-to-core contact h = 2000 W/(m²·K)):
- **v1_serpentine**: 0.02 kg/s: dP 1.85 kPa, TmaxPad1 51.8 °C, P_pump 0.035 W; 0.04 kg/s: dP 6.85 kPa, TmaxPad1 48.8 °C, P_pump 0.257 W; 0.06 kg/s: dP 14.99 kPa, TmaxPad1 47.8 °C, P_pump 0.844 W; 0.08 kg/s: dP 26.64 kPa, TmaxPad1 47.2 °C, P_pump 2.001 W
- **v2_parallel**: 0.02 kg/s: dP 1.55 kPa, TmaxPad1 64.8 °C, P_pump 0.029 W; 0.04 kg/s: dP 5.91 kPa, TmaxPad1 59.9 °C, P_pump 0.222 W; 0.06 kg/s: dP 13.13 kPa, TmaxPad1 57.4 °C, P_pump 0.740 W; 0.08 kg/s: dP 23.26 kPa, TmaxPad1 55.5 °C, P_pump 1.747 W
- **v3_pinfin**: 0.02 kg/s: dP 1.69 kPa, TmaxPad1 58.5 °C, P_pump 0.032 W; 0.04 kg/s: dP 6.53 kPa, TmaxPad1 53.4 °C, P_pump 0.245 W; 0.06 kg/s: dP 14.57 kPa, TmaxPad1 51.0 °C, P_pump 0.821 W; 0.08 kg/s: dP 25.87 kPa, TmaxPad1 49.8 °C, P_pump 1.943 W

Launch modal FEA: first dry-assembly modes are v1_serpentine f1 = 603.3 Hz, v2_parallel f1 = 606.3 Hz, v3_pinfin f1 = 601.4 Hz; all variants exceed the 100 Hz launch stiffness target.
Proof-pressure FEA (V3, 300/600 kPa): peak lid bowing 0.108/0.216 mm, peak pin-tip opening 0.269/0.538 mm, peak O-ring land opening 22.4/44.8 µm, peak gland fillet von Mises 34.9/69.8 MPa (FoS 3.95 at 600 kPa). Under the bolted-only constraint model the lid lifts from the pin tips at proof pressure and partially unloads O-ring compression.

Plots: `analysis/plots/01_pareto_thermal_hydraulic.png` through `09_sanity_checks.png`. Raw results: `analysis/results/`. Reproducibility scripts: `analysis/scripts/`.

---

## Tech Stack

| Tool | Purpose |
|---|---|
| SolidCraft MCP and desktop app | Parametric solid modeling, fillets, chamfers, booleans, topology and interference checks, STEP export |
| SolidCraft CLI | Headless scripted rebuild, metric verification, and matched screenshot rendering |
| JSON command scripts | Reproducible feature history for master and all variants |
| Markdown and JSON | Study documentation, comparison tables, and machine-readable audit summary |
| AK-Vortex CFD | 3D LBM internal flow, time-averaged snapshots, and steady conjugate heat transfer |
| CrucibleFEA | 3D T10 modal, tie/contact, and proof-pressure static FEA |

---

## Project Structure

```text
avionics-liquid-cold-plate/
├── AGENTS.md
├── README.md
├── coldplate_master.sc
├── analysis/
│   ├── cases/
│   ├── scripts/
│   ├── results/
│   └── plots/
├── audit/
│   └── verification.json
├── docs/
│   └── variant_comparison.md
├── drawings/
│   ├── CP-101-ASSY_revB2.scdwg
│   ├── CP-101-ASSY_revB2.pdf
│   ├── CP-101-ASSY_revB2.png
│   ├── CP-101-001_revB2.scdwg
│   ├── CP-101-001_revB2.pdf
│   ├── CP-101-001_revB2.png
│   ├── CP-101-002_revB2.scdwg
│   ├── CP-101-002_revB2.pdf
│   ├── CP-101-002_revB2.png
│   ├── coldplate_v3_drawing_package_revB2.pdf
│   └── archive/
│       └── revB/
│           ├── CP-101-ASSY.scdwg
│           ├── CP-101-ASSY.pdf
│           ├── CP-101-ASSY.png
│           ├── CP-101-001.scdwg
│           ├── CP-101-001.pdf
│           ├── CP-101-001.png
│           ├── CP-101-002.scdwg
│           ├── CP-101-002.pdf
│           ├── CP-101-002.png
│           └── coldplate_v3_drawing_package_revB.pdf
├── exports/
│   ├── coldplate_v1_serpentine/
│   │   ├── coldplate_v1_serpentine_assembly.step
│   │   ├── coldplate_v1_serpentine_fluid.step
│   │   └── coldplate_v1_serpentine_cht_full.step
│   ├── coldplate_v2_parallel/
│   │   ├── coldplate_v2_parallel_assembly.step
│   │   ├── coldplate_v2_parallel_fluid.step
│   │   └── coldplate_v2_parallel_cht_full.step
│   └── coldplate_v3_pinfin/
│       ├── coldplate_v3_pinfin_assembly.step
│       ├── coldplate_v3_pinfin_fluid.step
│       └── coldplate_v3_pinfin_cht_full.step
├── screenshots/
│   ├── coldplate_v1_serpentine/
│   ├── coldplate_v2_parallel/
│   └── coldplate_v3_pinfin/
├── scripts/
│   ├── build_master_01_base_solid.json
│   ├── build_master_02_base_cuts.json
│   ├── build_master_03_lid.json
│   ├── build_master_04_oring.json
│   ├── finish_master_05_chamfers.json
│   ├── variant_v1_01_core.json
│   ├── variant_v2_01_core.json
│   ├── variant_v3_01_core.json
│   ├── build_fluid_domain.json
│   ├── generate_core_scripts.py
│   ├── rebuild_all.sh
│   ├── check_build_metrics.py
│   ├── drawings/
│   │   └── build_drawings.py
│   └── screenshots/
│       ├── show_assembled.json
│       ├── show_open_top.json
│       ├── show_all.json
│       └── show_fluid_only.json
└── variants/
    ├── coldplate_v1_serpentine.sc
    ├── coldplate_v2_parallel.sc
    └── coldplate_v3_pinfin.sc
```

---

## Reproducing the Build

```bash
scripts/rebuild_all.sh
```

This command rebuilds the master and all three variants in `build/` using the bundled SolidCraft CLI, then runs the metric checker. A successful rebuild ends with:

```text
REBUILD CHECK: PASS
```

The interactive designs remain untouched. Open `coldplate_master.sc` or a file under `variants/` directly in SolidCraft to inspect or modify the geometry.

To rebuild and export the 3-sheet Rev B2 drawing package after the geometry build:

```bash
python3 scripts/drawings/build_drawings.py --sheet all
```

This writes the three `_revB2.scdwg` files, vector PDFs, and 300 DPI PNGs under `drawings/`, runs `solidcraft-cli check` on each sheet, and assembles `drawings/coldplate_v3_drawing_package_revB2.pdf`.

---

## Documentation

| Document | Contents |
|---|---|
| `docs/variant_comparison.md` | Full variant comparison, mass breakdown, verification evidence, modeling decisions |
| `audit/verification.json` | Machine-readable Rev B body volumes, surface counts, topology summaries, and check status |
| `drawings/` | Released Rev B2 3-sheet ASME Y14.5-2018 A3 drawing package: native `.scdwg`, vector PDF, and 300 DPI PNG per sheet plus combined PDF, with prior Rev B drawings archived |
| `AGENTS.md` | Quick commands, conventions, project map, and phase status |
| `README.md` | Primary technical report: visual overview, drawing package, CAD build breakdown, verification, and study hand-off |

---

## References

1. AS568 static face seal gland practice for O-ring sizing and compression.
2. ASM International, *Aluminum 6061-T6 Properties and Heat Treatment*, ASM Handbook.
3. Incropera, F.P. and DeWitt, D.P., *Fundamentals of Heat and Mass Transfer*, Wiley.
4. SolidCraft documentation for parametric modeling, topology inspection, interference checking, and STEP export.

---
