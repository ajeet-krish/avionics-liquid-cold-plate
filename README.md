# Avionics Liquid Cold Plate

*Thermal-Hydraulic Design, Core Comparison, and Structural Verification of a Compact Liquid Cold Plate*

<p align="center">
  <a href="renders/cold_plate/01_hero_assembled_16x9.png"><img src="renders/cold_plate/01_hero_assembled_16x9.webp" alt="Studio hero render of the assembled pin-fin liquid cold plate" width="100%"></a>
</p>
<p align="center"><em><strong>Figure 1.</strong> Assembled compact liquid cold plate featuring a satin 6061-T6 aluminum base, dark anodized lid, dual raised electronics thermal pads, opposite-corner Z-flow ports, and four Y-edge mounting lugs. Click for full-resolution PNG.</em></p>

---

## 1. Abstract

This project presents a compact, parametric liquid cold plate designed for spacecraft avionics and humanoid compute thermal management. The 196.0 x 152.0 x 19.5 mm assembly cools a 150 W primary compute pad and a 50 W secondary power-converter pad (200 W total) using 50/50 water-glycol entering at 25 °C. Three interchangeable internal cores (serpentine, parallel channel, and staggered pin-fin) share an identical outer envelope, O-ring sealed lid, and mounting interface so that thermal-hydraulic performance can be compared on an exact equal-package basis.

All three variants underwent a steady conjugate heat transfer (CHT) CFD sweep across 0.02 to 0.08 kg/s and six lid-to-core contact conductance levels (12 hydraulic cases and 72 thermal cases), paired with dry-assembly modal FEA and 300/600 kPa proof-pressure FEA in CrucibleFEA. At equal pumping power, the V1 serpentine core delivers the lowest peak Pad 1 temperature across the entire flow envelope (47.75 °C dry, 40.15 °C bonded at 0.04 kg/s). The locked Z-type V2 parallel manifold drives steady reverse flow in 5 to 7 of its 12 channels and should not be used without manifold redesign, while the V3 pin-fin core remains fully laminar (`Re_d,max` 39.3 to 157.2) with intermediate performance. Dry bolted lid-to-core contact accounts for 33.4% to 35.8% of the Pad 1 temperature rise above inlet compared with a bonded interface, making a foil shim or bonded joint a primary design lever. First dry natural frequencies span 601.4 to 606.3 Hz, clearing the 100 Hz launch stiffness target by more than 6x. All results are **solution-verified through conservation, equilibrium, analytical, and mesh-sensitivity checks; they are not yet experimentally test-validated.**

| Headline Metric | Value |
|---|---|
| Overall envelope | 196.0 x 152.0 x 19.5 mm (160.0 x 120.0 mm plate footprint) |
| Total heat load | 200 W (150 W Pad 1 + 50 W Pad 2; 25 °C water-glycol inlet) |
| Dry assembly mass | 706.2 g (V1) / 730.1 g (V2) / 702.9 g (V3) |
| Pressure drop at 0.04 kg/s | 3.07 kPa (V1) / 2.28 kPa (V2) / 2.29 kPa (V3) |
| Peak Pad 1 temp, dry / bonded (0.04 kg/s) | 47.75 / 40.15 °C (V1); 61.56 / 48.88 °C (V2); 52.79 / 42.84 °C (V3) |
| Overall thermal resistance, dry / bonded | 0.1137 / 0.0757 °C/W (V1); 0.1828 / 0.1194 (V2); 0.1390 / 0.0892 (V3) |
| First dry natural frequency | 603.3 Hz (V1) / 606.3 Hz (V2) / 601.4 Hz (V3) |
| Proof pressure fillet FoS (V3, 600 kPa) | 3.95 (69.8 MPa peak vs. 276 MPa yield) |
| Validation status | Solution-verified; not experimentally test-validated |

<p align="center"><em><strong>Table 1.</strong> Summary of key geometry, thermal-hydraulic, and structural verification metrics across the three cold plate variants.</em></p>

---

## 2. Design Objectives and Core Comparison

The cold plate was developed around four engineering goals:

1. **Compact thermal capacity:** Reject 200 W across asymmetric compute and power pads within a low-profile 19.5 mm height and ~700 g dry mass budget.
2. **Apples-to-apples core evaluation:** Hold the outer chassis, lid, O-ring gland, ports, and bolt pattern constant while varying only the internal core and conformal coolant volume.
3. **Launch and pressure robustness:** Maintain a dry-assembly first natural frequency well above 100 Hz and quantify lid bowing, pin lift-off, and O-ring unloading under 300 and 600 kPa proof pressures.
4. **Manufacturing clarity:** Pair the 3D CAD assembly with a complete three-sheet ASME Y14.5-2018 engineering drawing package covering the assembly, base, and lid.

Three internal cores were built inside the same 122.0 x 82.0 x 11.0 mm sealed cavity, shown side by side in Figure 2.

<p align="center">
  <a href="renders/cold_plate/03_three_variants_open.png"><img src="renders/cold_plate/03_three_variants_open.webp" alt="Serpentine, parallel, and pin-fin open baseplates side by side" width="100%"></a>
</p>
<p align="center"><em><strong>Figure 2.</strong> Open baseplate comparison in shared orientation (left to right): V1 serpentine (6 baffles, 7 passes), V2 parallel (11 fins, 12 channels), and V3 pin-fin (98 staggered pins).</em></p>

---

## 3. Mechanical Architecture and Materials

The structural chassis is a CNC-machined 6061-T6 aluminum base with integral Y-edge mounting lugs (4x Ø5.5 mm clearance holes for M5 fasteners), opposite-corner Z-flow side ports (Ø6.0 mm bores inside Ø12.0 mm bosses), and an O-ring gland enclosing the internal core. A 4.0 mm aluminum lid bolts to the base through 12 M4 holes and presents two raised mounting pads at Z = 18.0 to 19.5 mm: a 52.0 x 52.0 mm primary pad at (-26, 0) mm and a 34.0 x 52.0 mm secondary pad at (+34, 0) mm.

Between the base and lid sits a compressed stadium O-ring (1.80 x 1.35 mm section) inside a 2.4 mm wide by 1.35 mm deep groove with R0.4 mm root fillets. Figure 3 shows the exploded mechanical stack and sealing arrangement.

<p align="center">
  <a href="renders/cold_plate/04_exploded_pinfin.png"><img src="renders/cold_plate/04_exploded_pinfin.webp" alt="Exploded pin-fin cold plate assembly with O-ring, coolant volume, lid, fittings, and bolts" width="100%"></a>
</p>
<p align="center"><em><strong>Figure 3.</strong> Exploded view of the V3 pin-fin cold plate showing the machined base, conformal coolant volume, elastomeric face seal, anodized lid, port fittings, and M4 fastening pattern.</em></p>

A clear-lid cutaway and macro renders of each core highlight the internal wetted features, inlet plenums, and O-ring gland geometry (Figures 4 and 5).

<p align="center">
  <a href="renders/cold_plate/02_clear_lid_pinfin.png"><img src="renders/cold_plate/02_clear_lid_pinfin.webp" alt="Clear acrylic lid reveal of the pin-fin array and coolant volume" width="100%"></a>
</p>
<p align="center"><em><strong>Figure 4.</strong> Translucent-lid reveal of the V3 staggered pin-fin array, inlet and outlet headers, and perimeter seal groove.</em></p>

| V3 Pin-Fin Macro | V1 Serpentine Base | V2 Parallel Base |
|---|---|---|
| <a href="renders/cold_plate/05_parts/part_pinfin_macro.png"><img src="renders/cold_plate/05_parts/part_pinfin_macro.webp" alt="Macro render of the pin-fin array and inlet plenum" width="100%"></a> | <a href="renders/cold_plate/05_parts/part_serpentine_base.png"><img src="renders/cold_plate/05_parts/part_serpentine_base.webp" alt="Isolated serpentine baseplate and seal groove" width="100%"></a> | <a href="renders/cold_plate/05_parts/part_parallel_base.png"><img src="renders/cold_plate/05_parts/part_parallel_base.webp" alt="Isolated parallel manifold baseplate" width="100%"></a> |

<p align="center"><em><strong>Figure 5.</strong> Isolated core renders: V3 staggered pin-fin array macro (left), V1 serpentine baffles and seal groove (center), and V2 parallel longitudinal fins and Z-type headers (right).</em></p>

### 3.1 Materials and Mass Allocation

Table 2 summarizes the materials, volumes, and mass allocation across the four-body model. Dry mass includes the base, lid, and O-ring; coolant mass is tracked separately for the internal cavity and port bores.

| Component | Material | Density (kg/m³) | Key Function | V1 Volume (cm³) | V2 Volume (cm³) | V3 Volume (cm³) |
|---|---|---:|---|---:|---:|---:|
| `coldplate_base` | 6061-T6 aluminum | 2,700 | Structural chassis, ports, lugs, internal core | 178.918 | 187.774 | 177.709 |
| `coldplate_lid` | 6061-T6 aluminum | 2,700 | Cavity seal and raised thermal pads | 82.200 | 82.200 | 82.200 |
| `oring_seal` | EPDM or Viton | 1,300 | Static face seal (1.80 x 1.35 mm stadium) | 0.884 | 0.884 | 0.884 |
| **Dry assembly mass (g)** | | | | **706.17** | **730.08** | **702.90** |
| `fluid_domain` | 50/50 water-glycol | 1,065 | Conformal coolant volume (CFD only) | 97.322 | 88.465 | 98.531 |
| **Coolant mass (g)** | | | | **103.65** | **94.22** | **104.94** |
| **Wetted area (cm²)** | | | | **378.21** | **454.76** | **368.60** |

<p align="center"><em><strong>Table 2.</strong> Material assignments, component volumes, dry and wet mass breakdown, and wetted convective surface areas.</em></p>

### 3.2 Engineering Drawings

A three-sheet ASME Y14.5-2018 A3 drawing package documents the V3 pin-fin assembly, machined baseplate, and lid with full GD&T, datum schemes, section views, and hole patterns.

| Sheet 1: Assembly (`CP-101-ASSY`) | Sheet 2: Coldplate Base (`CP-101-001`) | Sheet 3: Coldplate Lid (`CP-101-002`) |
|---|---|---|
| <img src="drawings/CP-101-ASSY_revB2.png" alt="Sheet 1 CP-101-ASSY assembly drawing" width="100%"> | <img src="drawings/CP-101-001_revB2.png" alt="Sheet 2 CP-101-001 base drawing" width="100%"> | <img src="drawings/CP-101-002_revB2.png" alt="Sheet 3 CP-101-002 lid drawing" width="100%"> |

<p align="center"><em><strong>Figure 6.</strong> Three-sheet ASME Y14.5-2018 A3 drawing package covering top-level assembly, machined baseplate with Section B-B and Detail C, and lid with pad flatness and parallelism controls. Combined vector PDF: <a href="drawings/coldplate_v3_drawing_package_revB2.pdf"><code>drawings/coldplate_v3_drawing_package_revB2.pdf</code></a>.</em></p>

---

## 4. Operating Envelope and Internal Core Variants

Each variant shares the same 196.0 x 152.0 x 19.5 mm envelope, 0.6 mm exterior edge breaks (with the Z = 14.0 mm sealing seam, hole rims, and internal edges kept sharp), and opposite-corner Z-flow port placement (inlet at X = -98, Y = -35, Z = 7.25 mm; outlet at X = +98, Y = +35, Z = 7.25 mm).

| Variant | Core Architecture | Flow Path Geometry | Wetted Area (cm²) | Operating Role |
|---|---|---|---:|---|
| V1 Serpentine | 6 baffles (2 mm thick), 7 passes | 10 mm wide passes, 10 mm U-turns | 378.21 | Highest velocity, longest path, lowest Pad 1 temperature per watt of pumping power |
| V2 Parallel | 11 fins (2 mm thick), 12 channels | 5 mm wide channels, 12 mm end headers | 454.76 | Highest wetted area, but Z-manifold severely maldistributes flow |
| V3 Pin-Fin | 98 staggered pins (Ø4.0 mm) | 11 mm headers, 5.43 mm minimum inter-pin gap | 368.60 | Lowest pressure drop at 0.02 kg/s, compact pin bank, laminar flow regime |

<p align="center"><em><strong>Table 3.</strong> Internal core geometries and flow-path characteristics inside the shared 122.0 x 82.0 x 11.0 mm cavity.</em></p>

**Coolant and thermal boundary conditions:** 50/50 water-glycol (`rho` = 1,065 kg/m³, `mu` = 3.7 mPa.s, `cp` = 3,320 J/(kg.K), `k` = 0.405 W/(m.K)) enters at 25 °C across four mass flow rates (0.02, 0.04, 0.06, and 0.08 kg/s). Pad 1 dissipates 150 W and Pad 2 dissipates 50 W; external walls are adiabatic.

---

## 5. Thermal-Hydraulic and Structural Verification

### 5.1 Meshing, Boundary Conditions, and Conservation

Hydraulic cases (12 total) were solved with a steady incompressible SIMPLE finite-volume solver in AK-Vortex on a 196 x 82 x 11 fluid grid (1.0 mm cells, 88,356 fluid cells) with fixed inlet mass flow and fixed outlet pressure. All core Reynolds numbers are laminar; no turbulence model is applied. Coupled CHT thermal cases (72 total) ran on a 196 x 152 x 39 solid-fluid grid (1.0 x 1.0 x 0.5 mm) across six lid-to-core contact conductance levels: bonded, 100,000, 10,000, 8,000 (foil shim), 2,000 (dry bolted baseline), and 1,000 W/(m².K).

Every case passed conservation gates:
- Maximum hydraulic inlet/outlet mass error: **0.315%** (mid-core plane: **0.817%**)
- V2 parallel signed channel share sum: **99.999% to 100.000%**
- Maximum CHT energy balance error (72 cases): **0.445%**
- Maximum CHT fluid mass error (72 cases): **3.78e-06%**
- Proof-pressure FEA reaction equilibrium error: **2.23e-08%**

### 5.2 Hydraulic and Thermal Performance

Table 4 summarizes the full 12-case sweep at baseline dry bolted contact (h = 2,000 W/(m².K)), with bonded upper-bound temperatures in parentheses.

| Variant | Flow (kg/s) | Re core | dP total (kPa) | Pumping power (W) | Tmax Pad 1 dry / bonded (°C) | Tmax Pad 2 dry / bonded (°C) | R_th dry / bonded (°C/W) |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Serpentine | 0.02 | 514.8 | 0.981 | 0.0184 | 50.91 / 42.15 | 40.90 / 35.12 | 0.1295 / 0.0857 |
| V1 Serpentine | 0.04 | 1,029.6 | 3.072 | 0.1154 | 47.75 / 40.15 | 38.01 / 33.32 | 0.1137 / 0.0757 |
| V1 Serpentine | 0.06 | 1,544.4 | 6.222 | 0.3506 | 46.86 / 39.60 | 37.21 / 32.83 | 0.1093 / 0.0730 |
| V1 Serpentine | 0.08 | 2,059.2 | 10.371 | 0.7791 | 46.68 / 39.44 | 37.05 / 32.68 | 0.1084 / 0.0722 |
| V2 Parallel | 0.02 | 56.3 | 0.727 | 0.0137 | 68.35 / 55.50 | 53.82 / 46.02 | 0.2168 / 0.1525 |
| V2 Parallel | 0.04 | 112.6 | 2.279 | 0.0856 | 61.56 / 48.88 | 47.32 / 39.37 | 0.1828 / 0.1194 |
| V2 Parallel | 0.06 | 168.9 | 4.622 | 0.2604 | 57.17 / 45.24 | 44.39 / 36.83 | 0.1609 / 0.1012 |
| V2 Parallel | 0.08 | 225.2 | 7.761 | 0.5830 | 55.73 / 44.46 | 43.87 / 36.72 | 0.1536 / 0.0973 |
| V3 Pin-Fin | 0.02 | 39.3 | 0.725 | 0.0136 | 57.96 / 46.01 | 46.33 / 37.39 | 0.1648 / 0.1050 |
| V3 Pin-Fin | 0.04 | 78.6 | 2.288 | 0.0859 | 52.79 / 42.84 | 41.89 / 34.85 | 0.1390 / 0.0892 |
| V3 Pin-Fin | 0.06 | 117.9 | 4.672 | 0.2632 | 50.54 / 41.51 | 40.10 / 33.91 | 0.1277 / 0.0825 |
| V3 Pin-Fin | 0.08 | 157.2 | 7.848 | 0.5895 | 49.35 / 40.83 | 39.16 / 33.43 | 0.1218 / 0.0791 |

<p align="center"><em><strong>Table 4.</strong> Steady hydraulic and CHT thermal results across all 12 flow cases (baseline dry contact h = 2,000 W/(m².K), bonded in parentheses). For V3, core Re is pin-bank Re_d,max based on minimum open inter-pin area.</em></p>

**Key thermal-hydraulic findings:**
- **Equal-pumping-power ranking:** Using log-log fits of dry Pad 1 temperature at fixed pumping power, V1 leads at every evaluated point: 49.30 °C (V1) vs. 54.42 °C (V3) vs. 63.29 °C (V2) at 0.05 W, and 47.46 °C (V1) vs. 50.81 °C (V3) vs. 57.89 °C (V2) at 0.25 W.
- **V2 manifold maldistribution:** Aligning the inlet port with channels 1 and 2 pushes 103% to 121% of net flow through the first two channels and drives steady reverse flow in 5 to 7 of the 12 channels. V2 requires header redesign before thermal service.
- **V3 laminar regime:** At 0.02 to 0.08 kg/s, the pin-bank Reynolds number stays fully laminar (`Re_d,max` 39.3 to 157.2), so V3 does not realize turbulent wake mixing.
- **Contact conductance lever:** At 0.04 kg/s, dry bolted contact (2,000 W/(m².K)) incurs a 33.4% (V1), 34.7% (V2), and 35.8% (V3) penalty in Pad 1 temperature rise above inlet compared with a bonded interface. Adding a foil shim (8,000 W/(m².K)) recovers most of that margin while keeping the lid bolted.

### 5.3 Grid Sensitivity and Analytical Cross-Checks

A finer CHT grid (261 x 203 x 52 cells, ~2.4x cell count) was run at 0.04 kg/s dry contact for V1 and V3. Peak Pad 1 temperature shifted down by **5.25%** for V1 (47.75 to 45.24 °C; `R_th` -11.02%) and **3.52%** for V3 (52.79 to 50.93 °C; `R_th` -6.69%), showing the production grid is slightly conservative.

Pressure-drop scaling matches laminar friction plus inertial minor losses (log-log total dP exponents: V1 1.70, V2 1.70, V3 1.72). For V1, core total pressure drop matches Shah-London straight-duct friction across seven passes plus six 180 deg U-turn losses with a nearly constant implied K per turn of 3.70 to 4.21. For V2, flow-weighted core dP is 1.28 to 2.71x Shah-London friction at actual channel Reynolds numbers. An independent straight-duct benchmark agreed with the fully developed analytical value within 17% on the coarse grid (0.686 vs. 0.584 Pa).

### 5.4 Modal and Proof-Pressure FEA

Dry-assembly modal FEA in CrucibleFEA models 6061-T6 aluminum base and lid, EPDM O-ring, lumped masses of 1.0 kg on Pad 1 and 0.5 kg on Pad 2, fixed M5 lug holes, and tied M4 bolt patches. All three variants exceed the 100 Hz launch stiffness target by more than 6x.

| Variant | f1 (Hz) | f2 (Hz) | f3 (Hz) | f4 (Hz) | f5 (Hz) | f6 (Hz) |
|---|---:|---:|---:|---:|---:|---:|
| V1 Serpentine | 603.3 | 1,032.7 | 1,266.1 | 1,498.4 | 1,796.3 | 2,080.6 |
| V2 Parallel | 606.3 | 1,021.5 | 1,270.1 | 1,489.9 | 1,775.3 | 2,060.3 |
| V3 Pin-Fin | 601.4 | 1,028.6 | 1,256.1 | 1,501.2 | 1,795.3 | 2,075.8 |

<p align="center"><em><strong>Table 5.</strong> First six dry-assembly natural frequencies with 1.0 kg (Pad 1) and 0.5 kg (Pad 2) lumped payload masses.</em></p>

Proof-pressure FEA applies 300 kPa and 600 kPa internal gauge pressure to the V3 wetted cavity and port bores using unilateral Z contact at Z = 14.0 mm and a locally refined Tet10 mesh around the R0.4 mm O-ring gland fillets.

| Proof Pressure | Max Lid Bowing (mm) | Max Pin Opening (mm) | Max O-Ring Land Opening (µm) | Peak Fillet VM (MPa) | Overall Peak VM (MPa) | Fillet FoS (276 MPa yield) |
|---|---:|---:|---:|---:|---:|---:|
| 300 kPa | 0.1082 | 0.2689 | 22.4 (9.56 mean) | 34.9 | 39.7 | 7.90 |
| 600 kPa | 0.2165 | 0.5378 | 44.8 (19.13 mean) | 69.8 | 79.4 | 3.95 |

<p align="center"><em><strong>Table 6.</strong> V3 proof-pressure FEA results with reaction equilibrium error at 2.23e-08% (300 kPa) and 2.13e-08% (600 kPa).</em></p>

Roark flat-plate bounds for the bolted lid span (0.074 to 0.259 mm at 300 kPa; 0.148 to 0.518 mm at 600 kPa) bracket the FEA deflections. Although fillet stress stays well below yield (FoS 3.95 at 600 kPa), local pin-tip opening of 0.27 to 0.54 mm and peak O-ring land unloading of 1.7% to 3.3% (of 1.35 mm compression) would degrade dry bolted contact conductance toward 1,000 W/(m².K), raising Pad 1 temperature by up to 2.2 °C for V3 at 0.04 kg/s unless bonded or clamped.

### 5.5 Verification Figures

The nine figures below summarize the thermal-hydraulic Pareto frontier, flow sweeps, contact sensitivity, V2 maldistribution, pad temperature maps, coolant contours, modal behavior, and analytical sanity checks.

<p align="center">
  <img src="analysis/plots/01_pareto_thermal_hydraulic.png" alt="Thermal-hydraulic Pareto of peak Pad 1 temperature versus pressure drop" width="100%">
</p>
<p align="center"><em><strong>Figure 7.</strong> Thermal-hydraulic Pareto frontier (0.02 to 0.08 kg/s, dry contact): V1 achieves the lowest peak Pad 1 temperature at fixed pumping power.</em></p>

<p align="center">
  <img src="analysis/plots/02_flow_sweep_curves.png" alt="Overall thermal resistance and pumping power versus mass flow" width="100%">
</p>
<p align="center"><em><strong>Figure 8.</strong> Dry and bonded overall thermal resistance and pumping power versus coolant mass flow rate.</em></p>

<p align="center">
  <img src="analysis/plots/03_contact_conductance_sensitivity.png" alt="Lid-to-core contact conductance sensitivity" width="100%">
</p>
<p align="center"><em><strong>Figure 9.</strong> Sensitivity of Pad 1 temperature to lid-to-core contact conductance, showing the large recovery from a foil shim (8,000 W/(m².K)) relative to dry bolted contact (2,000 W/(m².K)).</em></p>

<p align="center">
  <img src="analysis/plots/04_v2_header_maldistribution.png" alt="V2 parallel-channel flow split" width="100%">
</p>
<p align="center"><em><strong>Figure 10.</strong> V2 parallel-channel signed flow split across all 12 channels. Negative bars indicate steady reverse flow driven by the Z-type header alignment.</em></p>

<p align="center">
  <img src="analysis/plots/05_pad_temperature_maps.png" alt="Top-face pad temperature maps at 0.04 kg/s" width="100%">
</p>
<p align="center"><em><strong>Figure 11.</strong> Top-face temperature maps for Pad 1 and Pad 2 at 0.04 kg/s and dry 2,000 W/(m².K) contact on a shared temperature scale.</em></p>

<p align="center">
  <img src="analysis/plots/06_fluid_contours_z7p25.png" alt="Port-centerline velocity and pressure contours at Z = 7.25 mm" width="100%">
</p>
<p align="center"><em><strong>Figure 12.</strong> Coolant velocity magnitude and gauge pressure at the port centerline plane (Z = 7.25 mm, 0.04 kg/s).</em></p>

<p align="center">
  <img src="analysis/plots/07_modal_shapes.png" alt="Top-lid modal deflection shapes" width="100%">
</p>
<p align="center"><em><strong>Figure 13.</strong> Normalized dry-assembly lid mode shapes for Modes 1, 2, and 3.</em></p>

<p align="center">
  <img src="analysis/plots/08_modal_frequency_spectrum.png" alt="Dry assembly modal frequency spectrum" width="100%">
</p>
<p align="center"><em><strong>Figure 14.</strong> Modes 1 to 6 across all three variants compared with the 100 Hz launch stiffness target.</em></p>

<p align="center">
  <img src="analysis/plots/09_sanity_checks.png" alt="Friction benchmarks, log-log scaling, and CHT energy balance" width="100%">
</p>
<p align="center"><em><strong>Figure 15.</strong> Analytical cross-checks comparing core pressure drop against Shah-London laminar friction, log-log pressure-drop scaling, and the CHT energy-balance distribution.</em></p>

### 5.6 Solver Assumptions

- **Idealized interface:** Lid-to-core contact conductance is modeled as uniform across the Z = 14.0 mm interface; pressure-induced lift-off is evaluated separately in FEA rather than coupled back into CHT.
- **Proof-pressure contact:** Linear elastic, frictionless unilateral Z contact with tied M4 bolt patches, no explicit elastomeric O-ring solid, and a 50 µm penetration tolerance.
- **High-flow convergence:** V1 at 0.04 to 0.08 kg/s and V2 at 0.06 kg/s exhibited minor pseudo-time limit cycles at inlet-port Reynolds numbers of 2,317 to 4,633; reported fields are averages over the final 80 outer iterations.

---

## 6. Limitations, Validation Status, and Future Work

All performance claims in this report are **solution-verified** (conservation-checked, equilibrium-checked, grid-sensitivity tested, and analytically bracketed), **not experimentally test-validated**. Physical prototyping and bench testing remain required before flight or production deployment.

Key limitations and recommended next steps:

1. **Experimental testing:** Fabricate a baseline V1 unit (and optionally V3) to run benchtop pressure-drop, thermal resistance, hydrostatic proof-pressure, and impact-hammer modal testing.
2. **Lid-to-core thermal interface:** Transition from dry bolted contact to a die-cut foil shim, brazed, or bonded joint to recover the 33% to 36% Pad 1 temperature-rise penalty and prevent contact degradation under internal pressure.
3. **V2 manifold redesign:** If a parallel-channel architecture is revisited, replace the corner-fed Z-manifold with a symmetric plenum, center-fed ports, or flow restrictors so all 12 channels stay forward and evenly loaded.
4. **High-flow CFD refinement:** Run unsteady transient simulations for V1 at 0.04 to 0.08 kg/s to resolve the residual pseudo-time limit cycles at high inlet-port Reynolds numbers.
5. **Confirm flight requirements:** Verify the applicable launch stiffness target, MEOP and proof factor, and pressure-vessel classification prior to hardware qualification.

---

## Appendix: Artifacts and Reproducibility

| Deliverable | Location |
|---|---|
| Full CFD and FEA technical report | [`docs/cfd_fea_report.md`](docs/cfd_fea_report.md) |
| Full variant comparison and CAD evidence | [`docs/variant_comparison.md`](docs/variant_comparison.md) |
| Machine-readable geometry audit | [`audit/verification.json`](audit/verification.json) |
| ASME Y14.5-2018 drawing package | [`drawings/`](drawings/) |
| STEP exports (assembly, fluid, full CHT) | [`exports/`](exports/) |
| Analysis datasets (JSON) and plots | [`analysis/results/`](analysis/results/), [`analysis/plots/`](analysis/plots/) |
| Studio renders and settings | [`renders/cold_plate/`](renders/cold_plate/) |
| Matched CAD screenshots | [`screenshots/`](screenshots/) |

<details>
<summary><strong>Reproduce the CAD rebuild, drawings, analysis, and renders</strong></summary>

```sh
# Rebuild CAD variants and verify geometry
scripts/rebuild_all.sh
python3 scripts/check_build_metrics.py

# Build the 3-sheet ASME Y14.5-2018 drawing package
python3 scripts/drawings/build_drawings.py --sheet all

# Run steady hydraulic and CHT sweeps
analysis/scripts/run_all_steady.sh
python3 analysis/scripts/process_flow.py
python3 analysis/scripts/generate_cht_configs.py
analysis/scripts/run_all_cht.sh

# Regenerate plots and full report
python3 analysis/scripts/analyze_and_plot.py
python3 analysis/scripts/build_report.py

# Render Blender Cycles studio portfolio suite
blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot all
```

</details>
