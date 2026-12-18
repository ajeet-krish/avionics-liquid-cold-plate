# CFD and FEA Study Report: Compact Avionics Liquid Cold Plate

Revision B locked CAD geometry; second-pass steady hydraulic convergence, steady CHT, analytical audit, and modal/proof FEA in extended AK-Vortex and CrucibleFEA.

## 1. Scope and model configuration

- **Coolant:** 50/50 water-glycol at 25 °C, rho = 1065 kg/m³, mu = 3.7 mPa.s, cp = 3320 J/(kg.K), k = 0.405 W/(m.K).
- **Mass flow sweep:** 0.02, 0.04, 0.06, 0.08 kg/s at each of V1/V2/V3; all 12 cases run natively with no field rescaling.
- **Hydraulic model:** steady incompressible SIMPLE finite-volume solver on the voxel fluid grid 196 x 82 x 11 (1.0 mm cells, 88,356 fluid cells), laminar viscosity, fixed mass flow at the inlet, fixed pressure at the outlet.
- **Heat load:** 150 W uniform flux on Pad 1 (52 x 52 mm, area 0.002704 m²) and 50 W on Pad 2 (34 x 52 mm, area 0.001768 m²); external surfaces adiabatic.
- **Contact-conductance sweep:** Z = 14.0 mm lid-to-core interface (core tips plus perimeter land): bonded (continuous solid), 1e5, 1e4, 8e3 (foil shim), 2e3 (dry metal-to-metal), 1e3 W/(m².K).
- **CHT grid:** 196 x 152 x 39 (1.0 mm x 1.0 mm x 0.5 mm) for the 72-case sweep; finer check grid 261 x 203 x 52 at 0.04 kg/s dry 2000 W/(m².K) for V1 and V3.
- **Modal FEA:** V1/V2/V3 dry assembly (6061-T6 base+lid, EPDM O-ring), 1.0 kg lumped on Pad 1 top nodes and 0.5 kg on Pad 2 top nodes, 4x M5 lug hole surfaces fixed, lid tied to base at the 12 M4 bolt patches, O-ring bonded to gland floor and lid underside.
- **Proof-pressure FEA:** V3 base+lid, internal gauge pressure 300 kPa and 600 kPa on wetted cavity, pin and port-bore walls, 12 M4 bolt patches tied, 4x M5 lugs fixed, unilateral Z contact check at Z = 14.0 mm (50 µm penetration tolerance), locally refined T10 mesh around the R0.4 mm O-ring gland fillets.

## 2. Solver extensions

### AK-Vortex
- **Steady hydraulic solver (`vortex steady`):** collocated finite-volume SIMPLE with Rhie-Chow face fluxes, symmetric Gauss-Seidel momentum solves, SSOR preconditioned CG pressure-correction solves, optional pseudo-time outer averaging (`avg_last`) for residual limit cycles, and optional restart from a prior snapshot.
- **Steady CHT solver (`vortex cht`):** voxelised base/lid/fluid masks, velocity-field interpolation from the steady hydraulic grid, divergence-free face-flux projection, upwind fluid advection, harmonic fluid-solid conduction, 6061-T6 solid conduction, Z = 14 contact conductance, pad heat flux, and global energy/mass balance diagnostics.
- **Legacy LBM internal-flow path** remains in the tree for method comparison; reported hydraulic and thermal fields use the steady solver.

### CrucibleFEA
- Lumped point-mass support in the consistent mass matrix, penalty tie springs, multi-node tie constraints, and T6 interface projection.
- New `FEA_ColdPlate` driver for modal and proof-pressure cases; computes global applied/reaction force equilibrium and writes top-lid triangulation for contour plots.

## 3. Hydraulic results

The 12 steady cases are run natively on the same grid. Reported core pressure drops are mass-weighted total-pressure losses between defined core sections: V1 pass 1 at x = -57.5 mm to pass 7 at x = +57.5 mm; V2 flow-weighted per-channel total pressure between x = -48.5 mm and x = +48.5 mm; V3 mass-weighted total pressure between x = -48.5 mm and x = +48.5 mm. `K_eff = dP_total / (0.5 rho v_port^2)` uses the 6 mm port velocity.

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

Hydraulic gates: maximum inlet/outlet plane mass balance error is 0.315% and maximum mid-core plane mass balance error is 0.817%, both below 1.0% on all 12 cases. V1/V2 core pressure drops are strictly positive in every case. For V3 the core column lists pin-bank Re_d,max with Re_d,open in parentheses: 39.3 (24.0), 78.6 (47.9), 117.9 (71.9), and 157.2 (95.9).

Convergence notes: V2 0.02/0.04 and V3 0.02/0.04/0.06/0.08 reached relative velocity change below 1e-4. V1 0.02 and V2 0.08 ran 300 outer iterations from a prior snapshot and reached momentum residual about 2e-5 and 8e-5 of the momentum scale. V1 0.04, 0.06, 0.08 and V2 0.06 exhibit a residual pseudo-time limit cycle (inlet-port Re 2317 to 4633 and serpentine U-turn unsteadiness); their reported fields are averages of the final 80 outer iterations, with final momentum residuals 2.5e-3, 3.5e-3, 8.6e-3 and 5.8e-5 respectively. Mass balance and integral pressure drops are stable; the limit-cycle behaviour is documented as a model limitation, not hidden.

### V2 parallel channel flow split

Channel shares are percentages of the inlet mass flow (signed, +x = core flow direction); the sum column is a genuine mid-core mass balance check, not a renormalisation.

| m_dot (kg/s) | Sum (% of m_dot) | Top-2 share (%) | Reverse channels | Channel percentages (ch 1..12) |
|---:|---:|---:|---:|---|
| 0.02 | 100.000 | 83.4 | 5 | 48.59, 54.05, 2.89, -2.33, -3.47, -3.00, -2.00, -0.74, 0.69, 1.98, 2.32, 1.02 |
| 0.04 | 100.000 | 80.1 | 7 | 53.46, 59.10, 6.27, -0.44, -2.97, -2.66, -1.91, -0.91, 0.30, 1.09, -1.73, -9.61 |
| 0.06 | 100.000 | 73.6 | 6 | 56.21, 61.47, 7.80, 2.43, -1.28, -2.41, -1.62, -0.52, 0.70, 1.38, -5.02, -19.13 |
| 0.08 | 99.999 | 72.1 | 5 | 57.67, 63.24, 8.00, 2.92, 0.99, -0.53, -0.88, -0.36, 0.43, 0.55, -8.15, -23.87 |

The steady calculation confirms that the V2 maldistribution is a genuine feature of the locked Z-type manifold, not an early-transient LBM artifact: the inlet jet aligned with channels 1 and 2 drives 103% to 121% of net flow through the first two channels, while 5 to 7 other channels carry steady reverse flow and close the header recirculation loop. The signed channel shares still sum to 100.0% of the inlet flow within 0.001%. Uniform-flow manifold redesign or flow balancing is required if V2 is to be considered for thermal service; no CAD change was made in this study.

### Recirculation and stagnation zones

| m_dot (kg/s) | V1 U-turn stagnation (%) | V1 U-turn recirculation (%) | V3 inlet stagnation (%) | V3 inlet recirculation (%) | V3 outlet stagnation (%) | V3 outlet recirculation (%) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.02 | 1.4 | 14.0 | 21.9 | 56.9 | 0.0 | 77.6 |
| 0.04 | 0.9 | 14.3 | 4.9 | 67.9 | 0.0 | 69.4 |
| 0.06 | 1.4 | 13.9 | 2.5 | 69.3 | 0.0 | 66.4 |
| 0.08 | 0.8 | 13.6 | 1.9 | 69.6 | 0.0 | 65.2 |

## 4. Thermal results (CHT)

All 72 sweep cases (12 flows x 6 contact levels) were solved on the steady hydraulic fields. Baseline is dry bolted contact h = 2000 W/(m².K); bonded upper bound in parentheses.

| Variant | m_dot | Tmax Pad1 dry/bonded (°C) | Tmax Pad2 dry/bonded (°C) | dT Pad1 dry (°C) | dT Pad2 dry (°C) | R_th dry/bonded (°C/W) | Coolant dT (°C) | Energy error dry (%) | Fluid mass error (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 0.02 | 50.91 / 42.15 | 40.90 / 35.12 | 11.25 | 7.00 | 0.1295 / 0.0857 | 3.00 | -0.377 | -0.000 |
| v1_serpentine | 0.04 | 47.75 / 40.15 | 38.01 / 33.32 | 10.26 | 5.78 | 0.1137 / 0.0757 | 1.50 | -0.410 | -0.000 |
| v1_serpentine | 0.06 | 46.86 / 39.60 | 37.21 / 32.83 | 9.97 | 5.44 | 0.1093 / 0.0730 | 1.00 | -0.402 | +0.000 |
| v1_serpentine | 0.08 | 46.68 / 39.44 | 37.05 / 32.68 | 9.97 | 5.48 | 0.1084 / 0.0722 | 0.75 | -0.404 | -0.000 |
| v2_parallel | 0.02 | 68.35 / 55.50 | 53.82 / 46.02 | 17.90 | 13.83 | 0.2168 / 0.1525 | 3.01 | -0.069 | -0.000 |
| v2_parallel | 0.04 | 61.56 / 48.88 | 47.32 / 39.37 | 15.09 | 11.02 | 0.1828 / 0.1194 | 1.50 | -0.287 | -0.000 |
| v2_parallel | 0.06 | 57.17 / 45.24 | 44.39 / 36.83 | 14.62 | 9.55 | 0.1609 / 0.1012 | 1.00 | -0.299 | +0.000 |
| v2_parallel | 0.08 | 55.73 / 44.46 | 43.87 / 36.72 | 14.89 | 9.51 | 0.1536 / 0.0973 | 0.75 | -0.199 | -0.000 |
| v3_pinfin | 0.02 | 57.96 / 46.01 | 46.33 / 37.39 | 14.44 | 9.46 | 0.1648 / 0.1050 | 3.00 | -0.291 | -0.000 |
| v3_pinfin | 0.04 | 52.79 / 42.84 | 41.89 / 34.85 | 12.37 | 8.06 | 0.1390 / 0.0892 | 1.50 | -0.258 | -0.000 |
| v3_pinfin | 0.06 | 50.54 / 41.51 | 40.10 / 33.91 | 11.47 | 7.26 | 0.1277 / 0.0825 | 1.00 | -0.329 | +0.000 |
| v3_pinfin | 0.08 | 49.35 / 40.83 | 39.16 / 33.43 | 10.94 | 6.80 | 0.1218 / 0.0791 | 0.75 | -0.357 | -0.000 |

CHT balance gates: maximum |energy balance error| = 0.445% (target < 1.0%) over all 72 cases; maximum |fluid mass balance error| = 0.000% (target < 0.5%).

### Contact conductance sensitivity at 0.04 kg/s

| Variant | h = 1000 | h = 2000 dry | h = 8000 foil | h = 1e5 | bonded | Dry-to-bonded penalty (%) |
|---|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 49.28 | 47.75 | 44.30 | 40.70 | 40.15 | 33.4 |
| v2_parallel | 66.07 | 61.56 | 54.32 | 49.50 | 48.88 | 34.7 |
| v3_pinfin | 55.03 | 52.79 | 48.16 | 43.55 | 42.84 | 35.8 |

The dry-to-bonded penalty denominator is the dry Pad 1 temperature rise above the 25 °C coolant inlet: penalty = (Tmax,dry - Tmax,bonded) / (Tmax,dry - 25 °C) x 100. It is not an absolute-temperature ratio and not a percentage of the bonded rise. The same percentage convention is used for contact-conductance penalties in this section.

### Finer-grid CHT check (0.04 kg/s, dry 2000 W/m².K)

| Variant | Base Tmax Pad1 (°C) | Fine Tmax Pad1 (°C) | Shift (%) | Base R_th (°C/W) | Fine R_th (°C/W) | Shift (%) |
|---|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 47.75 | 45.24 | -5.25 | 0.1137 | 0.1012 | -11.02 |
| v3_pinfin | 52.79 | 50.93 | -3.52 | 0.1390 | 0.1297 | -6.69 |

The fine check uses a 261 x 203 x 52 grid (0.75 mm lateral, 0.375 mm vertical, about 2.4x cell count). Percent shifts are (fine - base) / base x 100. The fine-grid voxelization also resolves slightly more Z = 14 contact and pad area: v1_serpentine: contact area 0.009024 to 0.009577 m2 (+6.1%), pad 1 area 0.002704 to 0.002720 m2; v3_pinfin: contact area 0.008856 to 0.009269 m2 (+4.7%), pad 1 area 0.002704 to 0.002720 m2. The reported shifts therefore combine finer thermal resolution with the larger resolved contact area; the coarse 1 mm/0.5 mm production grid is conservative, since the finer grid gives lower Tmax Pad 1 and lower R_th. Grid sensitivity should be quoted with the shifts above.

Figures: `analysis/plots/01_pareto_thermal_hydraulic.png`, `02_flow_sweep_curves.png`, `03_contact_conductance_sensitivity.png`, `04_v2_header_maldistribution.png`, `05_pad_temperature_maps.png`, `06_fluid_contours_z7p25.png`.

## 5. Structural FEA results

### Launch modal analysis (dry assembly)

| Variant | f1 (Hz) | f2 | f3 | f4 | f5 | f6 | f1 > 100 Hz |
|---|---:|---:|---:|---:|---:|---:|---|
| v1_serpentine | 603.3 | 1032.7 | 1266.1 | 1498.4 | 1796.3 | 2080.6 | PASS |
| v2_parallel | 606.3 | 1021.5 | 1270.1 | 1489.9 | 1775.3 | 2060.3 | PASS |
| v3_pinfin | 601.4 | 1028.6 | 1256.1 | 1501.2 | 1795.3 | 2075.8 | PASS |

Figure: `analysis/plots/07_modal_shapes.png`, `08_modal_frequency_spectrum.png`.

### Proof-pressure static FEA (V3 pin-fin)

| Pressure | Max lid bowing (mm) | Max pin opening (mm) | Max O-ring land opening (mm) | Mean O-ring land opening (µm) | Peak fillet von Mises (MPa) | Overall peak von Mises (MPa) | FoS fillet (yield 276 MPa) | Active contacts | Applied Fz (N) | Reaction Fz (N) | Equilibrium error (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 300 kPa | 0.1082 | 0.2689 | 0.0224 | 9.56 | 34.9 | 39.7 | 7.90 | 0 | -84.58 | 84.58 | 2.23e-08 |
| 600 kPa | 0.2165 | 0.5378 | 0.0448 | 19.13 | 69.8 | 79.4 | 3.95 | 0 | -169.16 | 169.16 | 2.13e-08 |

Global FEA reaction equilibrium: sum applied Fz + sum reaction Fz is zero to 2.23e-08% of the applied load at both proof pressures, below the 0.1% gate.

Pin-opening interpretation: pin opening is the maximum relative Z separation between the lid inner face and the underlying pin-fin top at the Z = 14.0 mm interface, positive when contact is lost. It is a local lid-bowing separation between bolts, not a failure of the bolted joint. At 300/600 kPa the lid bows about 0.108/0.216 mm and opens locally by 0.269/0.538 mm; the O-ring land opens by 22.4/44.8 µm peak and unloads 1.7%/3.3% of the 1.35 mm gland compression at the peak (mean unloading 0.7%/1.4%).

Roark flat-plate bounds at 300 kPa: for the bolted lid span, the clamped and simply supported plate solutions give 0.074 mm and 0.259 mm central deflection; the FEA 0.108 mm lies inside those bounds. At 600 kPa the bounds scale linearly to 0.148 mm and 0.518 mm, bracketing the FEA 0.216 mm.

Thermal lift-off implication: the CHT baseline assumes a continuous dry bolted lid-to-core conductance of 2000 W/(m².K). At proof pressure the lid opens 0.27 to 0.54 mm locally at the pin tips and partially unloads the O-ring land, so a bolted-only design would see local contact degradation toward the 1000 W/(m².K) sensitivity case, raising Pad 1 temperature and R_th (at 0.04 kg/s the h = 1000 versus h = 2000 penalty is +1.5 °C for V1, +4.5 °C for V2 and +2.2 °C for V3); the bonded or clamped interface is required to preserve the CHT dry-contact performance.

Mesh convergence check on the fillet hotspot: unrefined base mesh at 600 kPa gives peak fillet von Mises 55.1 MPa versus 69.8 MPa on the locally refined mesh.

## 6. Analytical sanity checks

- CHT global energy balance: max |error| = 0.445% (target < 1.0%).
- CHT fluid mass balance: max |error| = 0.000% (target < 0.5%).
- Steady inlet/outlet plane mass balance: max |error| = 0.315% (target < 1.0%).
- Steady mid-core plane mass balance: max |error| = 0.817% (target < 1.0%).
- V2 channel split sum: max |sum - 100%| = 0.001% of m_dot (target < 1.0%).
- FEA proof reaction equilibrium: max |error| = 2.23e-08% (target < 0.1%).

### Friction benchmark (steady core pressure drop vs laminar Shah-London friction)

| Variant | m_dot | Re channel | fRe | dP Shah straight (Pa) | dP core total (Pa) | Ratio core/Shah | Flow-weighted Shah (Pa) | Ratio core/flow-weighted | Minor-loss metric |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| v1_serpentine | 0.02 | 514.8 | 57.05 | 128.7 | 521.1 | 4.05 | - | - | K_U-turn = 4.21 (6 turns) |
| v1_serpentine | 0.04 | 1029.6 | 57.05 | 257.4 | 1732.6 | 6.73 | - | - | K_U-turn = 3.96 (6 turns) |
| v1_serpentine | 0.06 | 1544.4 | 57.05 | 386.2 | 3606.4 | 9.34 | - | - | K_U-turn = 3.84 (6 turns) |
| v1_serpentine | 0.08 | 2059.2 | 57.05 | 514.9 | 6027.2 | 11.71 | - | - | K_U-turn = 3.70 (6 turns) |
| v2_parallel | 0.02 | 56.3 | 63.58 | 6.9 | 46.2 | 6.66 | 36.08 | 1.28 | top-2 share 83.4%, reverse 5 |
| v2_parallel | 0.04 | 112.6 | 63.58 | 13.9 | 139.2 | 10.03 | 77.16 | 1.80 | top-2 share 80.1%, reverse 7 |
| v2_parallel | 0.06 | 168.9 | 63.58 | 20.8 | 268.7 | 12.91 | 115.69 | 2.32 | top-2 share 73.6%, reverse 6 |
| v2_parallel | 0.08 | 225.2 | 63.58 | 27.8 | 433.6 | 15.62 | 159.72 | 2.71 | top-2 share 72.1%, reverse 5 |

The V1 core total pressure drop equals the Shah-London straight-channel friction for 7 x 112 mm passes plus six 180 degree U-turn minor losses with an implied K per turn of 3.70 to 4.21, nearly constant across the sweep; the ratio to the straight friction alone therefore rises from 4.05 to 11.71 as inertial turn losses dominate. The V2 core total pressure drop, weighted by the actual channel flows, is 1.28 to 2.71 times the Shah-London friction at those actual channel Reynolds numbers, consistent with entry, exit and mixing losses. The much larger ratio to the uniform-flow Shah-London value (6.66 to 15.62) is caused by the severe manifold maldistribution (channels 1 and 2 carry most of the flow, while 5 to 7 channels run reverse); it is not a friction-correlation failure. Gnielinski is not applicable because all channel Reynolds numbers are laminar.

Log-log pressure-drop exponents (total device dP): v1_serpentine: 1.70, v2_parallel: 1.70, v3_pinfin: 1.72. Core total-pressure exponents: v1_serpentine: 1.77, v2_parallel: 1.61, v3_pinfin: 1.74. Values between 1 and 2 are physically consistent with laminar friction (mass flow to the first power) plus inertial minor losses and port/entry losses (mass flow squared); they are not evidence of turbulence.

Effective resistance coefficient K_eff = dP_total / (0.5 rho v_port^2) decreases with flow: v1_serpentine: 0.02 kg/s 4.18, 0.04 kg/s 3.27, 0.06 kg/s 2.94, 0.08 kg/s 2.76; v2_parallel: 0.02 kg/s 3.09, 0.04 kg/s 2.43, 0.06 kg/s 2.19, 0.08 kg/s 2.06; v3_pinfin: 0.02 kg/s 3.09, 0.04 kg/s 2.44, 0.06 kg/s 2.21, 0.08 kg/s 2.09.

## 7. Conclusions and end-goal assessment

Equal-pumping-power Pareto comparison (dry bolted 2000 W/(m².K), Pad 1 temperature rise above 25 °C). Values are log-log fits of the four CHT-dry points per variant evaluated at fixed pumping power; 0.5 W is included as a within-range anchor. 1.0 W is extrapolated beyond the 0.08 kg/s sweep (max sweep pumping power: V1 0.78 W, V2 0.58 W, V3 0.59 W).

| P_pump (W) | V1 dT / Tmax (°C) | V2 dT / Tmax (°C) | V3 dT / Tmax (°C) | Lowest Tmax |
|---:|---:|---:|---:|---|
| 0.05 | 24.30 / 49.30 | 38.29 / 63.29 | 29.42 / 54.42 | v1_serpentine |
| 0.25 | 22.46 / 47.46 | 32.89 / 57.89 | 25.81 / 50.81 | v1_serpentine |
| 0.50 | 21.71 / 46.71 | 30.80 / 55.80 | 24.40 / 49.40 | v1_serpentine |
| 1.00 | 20.98 / 45.98 | 28.85 / 53.85 | 23.07 / 48.07 | v1_serpentine |

Optional product dT_pad1 x P_pump (°C.W) at the same fixed pumping powers:

| P_pump (W) | V1 | V2 | V3 |
|---:|---:|---:|---:|
| 0.05 | 1.22 | 1.91 | 1.47 |
| 0.25 | 5.61 | 8.22 | 6.45 |
| 0.50 | 10.85 | 15.40 | 12.20 |
| 1.00 | 20.98 | 28.85 | 23.07 |

Core flow is laminar at the specified mass flows (channel Re about 500 to 2100 for V1, 56 to 225 for V2, and pin-bank Re_d,max 39.3 to 157.2 for V3). The V3 pin array does not enter a turbulent wake-mixing regime, so its boundary-layer restart/turbulent mixing advantage is not realised at 0.02 to 0.08 kg/s. At equal pumping power the V1 serpentine has the lowest dry Pad 1 temperature and the V2 parallel core the highest, with V3 intermediate; the V2 Z-manifold maldistribution and steady reverse flow make it the weakest thermal-hydraulic option. The second-pass steady results replace the provisional first-pass LBM ordering with the same qualitative ranking.

Launch stiffness: all three dry assemblies exceed the 100 Hz target with first modes above 600 Hz. Proof-pressure integrity: the linear contact model predicts lid bowing of 0.108 mm at 300 kPa and 0.216 mm at 600 kPa, local pin opening of 0.269 mm / 0.538 mm, O-ring land opening of 22.4 / 44.8 µm peak (1.7% / 3.3% peak unloading of the 1.35 mm gland compression), and gland fillet peak von Mises stress below yield (FoS about 4 at 600 kPa). Reaction equilibrium closes to 2.2e-8% and 2.1e-8%, and Roark flat-plate bounds bracket the FEA bowing. Under a bolted-only design the lid does not remain in continuous contact with the pin tips at proof pressure, so dry-contact thermal performance is at risk and a bonded or clamped interface is recommended.

## 8. Limitations and model notes

- **Steady hydraulic model:** 196 x 82 x 11 voxel grid (1.0 mm cells), laminar viscosity, SIMPLE with under-relaxation. The 0.06 and 0.08 kg/s inlet-port Reynolds numbers (3475 and 4633) are transitional, and the serpentine turns and port contractions can sustain a pseudo-time limit cycle; V1 0.04, 0.06, 0.08 and V2 0.06 are reported as final-80-outer pseudo-time averages, while V1 0.02 and V2 0.08 are 300-iteration runs with momentum residuals of 2e-5 and 8e-5 relative. Integral mass balances and pressure drops are stable, but point-wise velocity uncertainty in the high-flow limit-cycle cases is larger than in the converged low-flow cases.
- **V2 manifold:** locked CAD geometry has a Z-type 12 mm header with the inlet port aligned to channels 1 and 2 and the outlet port aligned to channels 11 and 12. The steady solver confirms severe maldistribution and steady reverse flow in 5 to 7 channels; the channel split sums to 100.0% of inlet flow, but the design is not flow-balanced. No CAD redesign was performed.
- **V3 pin-bank Reynolds numbers:** corrected to Re_d,max = 39.3, 78.6, 117.9, 157.2 with Re_d,open = 24.0, 47.9, 71.9, 95.9 based on the minimum open inter-pin area 50 x 11 mm and the open 82 x 11 mm header/cavity area with d_pin = 4.0 mm.
- **Gnielinski correlation:** valid for turbulent duct flow Re > about 3000; all V1/V2 channel Reynolds numbers are laminar, so the laminar Shah-London fRe correlation is the meaningful benchmark and Gnielinski is listed as not applicable.
- **CHT grid:** 196 x 152 x 39 (1.0 mm x 1.0 mm x 0.5 mm), 6061-T6 conduction, Z = 14 contact conductance. The fine-grid check (261 x 203 x 52) at 0.04 kg/s dry 2000 W/(m².K) for V1 and V3 is reported in Section 4; the percent shifts bound grid sensitivity for Tmax Pad 1 and R_th.
- **Contact model:** contact-conductance values apply uniformly over the Z = 14 interface (core tips plus perimeter land); foil shim 8000 W/(m².K), dry metal-to-metal 2000 W/(m².K), bonded represented by continuous solid conduction.
- **Proof-pressure contact:** frictionless unilateral Z contact with a 50 µm penetration tolerance; free-interface maximum penetrations are 9.7 µm (300 kPa) and 19.4 µm (600 kPa), so contact closure changes only a small part of the response. Bolt patches are tied in all translations. No explicit O-ring solid is included in the proof model; O-ring unloading is evaluated from base-lid relative displacement around the gland.
- **Thermal lift-off:** the proof model shows the lid opens at the pin tips under internal pressure; the CHT dry-contact baseline does not include pressure-induced lift-off or temperature-dependent conductance. The h = 1000 to 2000 W/(m².K) sensitivity quantifies the resulting thermal risk.
- **Modal model:** O-ring modelled as bonded EPDM solid; 1.0 kg and 0.5 kg point masses distributed over the pad top-surface nodes; lid-base tied only at the 12 M4 bolt patches.
- **Fillet stress:** peak von Mises is a local hot-spot value on a T10 mesh refined along the R0.4 gland fillet; coarse/refined comparison indicates mesh sensitivity.
- **No CAD or drawing changes were made; all Revision B geometry and drawings remain locked.**

## 9. Reproducibility

- Steady hydraulic configs: `analysis/cases/steady_*.json` (baseline), production continuations documented in `analysis/scripts/run_all_steady.sh`; solver `vortex steady` in AK-Vortex.
- CHT configs: `analysis/cases/cht_*.json` and `analysis/cases/cht_fine_*.json`; regenerated with `python3 analysis/scripts/generate_cht_configs.py`; runner `analysis/scripts/run_all_cht.sh`.
- Post-processing and plots: `python3 analysis/scripts/process_flow.py` then `python3 analysis/scripts/analyze_and_plot.py`; report: `python3 analysis/scripts/build_report.py`.
- FEA meshes: `analysis/work/mesh/`; drivers: `FEA_ColdPlate modal/proof` in CrucibleFEA.
- Raw result JSON: `analysis/results/flow/`, `analysis/results/cfd/`, `analysis/results/cfd_fine/`, `analysis/results/fea/`, `analysis/results/sanity_checks.json`.

## 10. Before-vs-after verification summary

| Check | Before (first pass) | After (second pass) | Status |
|---|---|---|---|
| Hydraulic fields | 12,000-step time-averaged 3D LBM on 261 x 109 x 16 (0.75 mm); V1 0.08 rescaled from 0.06 | 12 native steady SIMPLE cases on 196 x 82 x 11 (1.0 mm); no rescaling; high-flow limit-cycle cases averaged | Complete |
| Inlet/outlet mass balance | V1 -1.67 to -3.08%, V2 -7.18 to -7.75%, V3 +2.76 to +3.28% | max 0.315% on all 12 cases | Pass (<1.0%) |
| Mid-core plane mass balance | 3 to 8% | max 0.817% on all 12 cases | Pass (<1.0%) |
| V1 core pressure drop | -15.8 to -270.8 Pa (negative) | +521 to +6027 Pa; ratio to Shah-London straight friction 4.05 to 11.71; implied K per U-turn 3.70 to 4.21 | Pass (positive and explained) |
| V2 core pressure drop | -0.55 to +1.61 Pa (mostly negative) | +46 to +434 Pa; ratio to flow-weighted Shah-London 1.28 to 2.71; nominal uniform ratio 6.66 to 15.62 due to maldistribution | Pass (positive and explained) |
| V2 channel split | LBM transient backflow, negative channels; sum 100% | Steady split sums to 100.0 +/-0.001% of m_dot; 5 to 7 channels have steady reverse flow (Z-manifold recirculation); channels 1-2 carry 103% to 121% of net flow (72% to 83% of absolute channel flow) | Resolved as physical design finding |
| Pressure-drop exponent | Total 1.93 / 1.96 / 1.97 (V1/V2/V3) | Total 1.70 / 1.70 / 1.72; core 1.77 / 1.61 / 1.74; K_eff reported per case | Pass (physically consistent) |
| V3 pin-bank Reynolds | Re_core 3.3 / 6.7 / 10.0 / 13.4 | Re_d,max 39.3 / 78.6 / 117.9 / 157.2 (Re_d,open 24.0 / 47.9 / 71.9 / 95.9) | Corrected |
| CHT sweep | First-pass LBM fields; energy max 0.465%, mass max 0.337% | All 72 cases rerun on steady fields; energy max 0.445%, mass max 0.000004%; targets <1.0% and <0.5% | Pass |
| Finer CHT grid | Not run | V1/V3 at 0.04 kg/s dry 2000 W/(m².K), 261 x 203 x 52; percent shifts in Tmax Pad1 and R_th reported in Section 4 | Complete |
| Equal-pumping Pareto | Inverted dT_pad1 / P_pump ranking | Equal-power table at 0.05, 0.25, 0.5 and 1.0 W plus dT_pad1 x P_pump; V1 lowest Tmax | Corrected |
| Section 4 percentage denominator | Unspecified | Defined as dry rise above 25 °C inlet for dry-to-bonded/contact penalties | Clarified |
| FEA reaction equilibrium | Not reported | Applied vs reaction Fz error 2.2e-8% and 2.1e-8% at 300/600 kPa | Pass (<0.1%) |
| Pin opening, Roark, lift-off | Not explained / not compared | Pin-opening definition added; Roark bounds 0.074 to 0.259 mm at 300 kPa bracket FEA 0.108 mm; thermal lift-off risk linked to h sensitivity | Complete |
| Plots 01, 03, 04, 06, 07, 09 | Axis padding, bonded handling, negative bar labeling, contour plane/label, triangulation, target-line scale defects | Fixed; 9 plots regenerated and visually inspected against documented numbers | Complete |
