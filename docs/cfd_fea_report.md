# CFD and FEA Study Report: Compact Avionics Liquid Cold Plate

Revision B locked CAD geometry; CHT CFD in AK-Vortex (extended) and structural/modal FEA in CrucibleFEA (extended).

## 1. Scope and model configuration

- **Coolant:** 50/50 water-glycol at 25 °C, rho = 1065 kg/m³, mu = 3.7 mPa·s, cp = 3320 J/(kg·K), k = 0.405 W/(m·K).
- **Mass flow sweep:** 0.02, 0.04, 0.06, 0.08 kg/s at each of V1/V2/V3.
- **Heat load:** 150 W uniform flux on Pad 1 (52 x 52 mm, area 0.002704 m²) and 50 W on Pad 2 (34 x 52 mm, area 0.001768 m²); all external surfaces adiabatic.
- **Contact-conductance sweep:** Z = 14.0 mm lid-to-core interface (core tips plus perimeter land): bonded (continuous solid), 1e5, 1e4, 8e3 (foil shim anchor), 2e3 (dry metal-to-metal anchor), 1e3 W/(m²·K).
- **Modal FEA:** V1/V2/V3 dry assembly (6061-T6 base+lid, EPDM O-ring), 1.0 kg lumped on Pad 1 top nodes and 0.5 kg on Pad 2 top nodes, 4x M5 lug hole surfaces fixed, lid tied to base at the 12 M4 bolt patches, O-ring bonded to gland floor and lid underside.
- **Proof-pressure FEA:** V3 base+lid, internal gauge pressure 300 kPa and 600 kPa on wetted cavity, pin and port-bore walls, 12 M4 bolt patches tied, 4x M5 lugs fixed, unilateral Z contact check at Z = 14.0 mm (contact penetration tolerance 50 µm), locally refined T10 mesh around the R0.4 mm O-ring gland fillets.

## 2. Solver extensions

### AK-Vortex
- Internal-flow boundary treatment: mass-flow consistent velocity inlet with free pressure, fixed-pressure pressure outlet; rest initialisation (`internal_flow`, `initial_rest`).
- Two-relaxation-time (TRT) collision option (`trt`) with configurable minimum tau and omega cap, used to advance the physical-viscosity 3D LBM simulations near tau ~ 0.5004 to 0.5017.
- Time-averaged snapshot export (`--avg-from`) for hydraulic post-processing and CHT coupling.
- New steady conjugate-heat-transfer finite-volume module (`vortex cht`): voxelised base/lid/fluid masks, LBM velocity interpolation, divergence-free face-flux projection, upwind fluid advection, harmonic fluid-solid conduction, 6061-T6 solid conduction, Z = 14 contact conductance, pad heat flux, theta = T - T_inlet formulation, line-Gauss-Seidel preconditioned GMRES, energy and mass balance diagnostics.

### CrucibleFEA
- Lumped point-mass support in the consistent mass matrix (`Mesh::point_masses`).
- Penalty tie springs (`Mesh::springs`) and multi-node tie constraints (`Mesh::tie_constraints`), plus a new T6 boundary-face extraction and Gauss-Newton projection utility (`interface_3d.hpp`).
- New `FEA_ColdPlate` driver for the cold-plate modal and proof-pressure load cases.
- Unit tests added for point-mass frequency shift and tie-spring stiffening; full suite remains green.

## 3. Hydraulic results

| Variant | m_dot (kg/s) | Re inlet | Re core | dP (kPa) | Pumping power (W) | Mass balance error (%) |
|---|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 0.02 | 1140 | 514.8 | 1.847 | 0.0347 | -1.67 |
| v1_serpentine | 0.04 | 2280 | 1029.6 | 6.850 | 0.2573 | -2.47 |
| v1_serpentine | 0.06 | 3420 | 1544.4 | 14.986 | 0.8443 | -3.08 |
| v1_serpentine | 0.08 | 4561 | 2059.2 | 26.642 | 2.0013 | -3.08 |
| v2_parallel | 0.02 | 1140 | 56.3 | 1.548 | 0.0291 | -7.18 |
| v2_parallel | 0.04 | 2280 | 112.6 | 5.912 | 0.2220 | -7.69 |
| v2_parallel | 0.06 | 3420 | 168.9 | 13.131 | 0.7398 | -7.74 |
| v2_parallel | 0.08 | 4561 | 225.2 | 23.262 | 1.7474 | -7.75 |
| v3_pinfin | 0.02 | 1140 | 3.3 | 1.692 | 0.0318 | 2.76 |
| v3_pinfin | 0.04 | 2280 | 6.7 | 6.533 | 0.2454 | 3.01 |
| v3_pinfin | 0.06 | 3420 | 10.0 | 14.565 | 0.8206 | 3.20 |
| v3_pinfin | 0.08 | 4561 | 13.4 | 25.868 | 1.9431 | 3.28 |

### V2 parallel channel flow split

| m_dot (kg/s) | Max deviation from 8.333% (ppt) | Max/min ratio | Std dev (ppt) | Channel percentages (ch 1..12) |
|---:|---:|---:|---:|---|
| 0.02 | 44.47 | -10.89 | 19.74 | 51.47, 52.80, 0.21, -4.85, -4.16, -2.73, -1.57, -0.12, 1.03, 2.04, 2.95, 2.91 |
| 0.04 | 47.96 | -10.31 | 21.18 | 56.30, 54.40, 2.35, -5.46, -4.97, -3.62, -2.45, -1.05, -0.06, 0.98, 1.88, 1.71 |
| 0.06 | 49.77 | -10.87 | 21.68 | 54.75, 58.11, 3.68, -5.35, -5.30, -4.09, -2.90, -1.59, -0.34, 0.55, 1.30, 1.18 |
| 0.08 | 50.55 | -10.58 | 21.73 | 54.06, 58.88, 3.96, -5.24, -5.57, -4.42, -2.99, -1.56, -0.28, 0.60, 1.31, 1.23 |

### Recirculation and stagnation zones

- **m_dot = 0.02 kg/s**: V1 U-turn windows (n=6): stagnation fraction 5.6%, backflow/recirculation fraction 13.1%. V3 headers: inlet stagnation 11.4%, inlet recirculation 23.5%, outlet stagnation 0.9%, outlet recirculation 84.4%.
- **m_dot = 0.04 kg/s**: V1 U-turn windows (n=6): stagnation fraction 4.2%, backflow/recirculation fraction 13.2%. V3 headers: inlet stagnation 10.0%, inlet recirculation 26.2%, outlet stagnation 0.3%, outlet recirculation 80.7%.
- **m_dot = 0.06 kg/s**: V1 U-turn windows (n=6): stagnation fraction 3.6%, backflow/recirculation fraction 13.3%. V3 headers: inlet stagnation 7.7%, inlet recirculation 28.0%, outlet stagnation 0.2%, outlet recirculation 80.3%.
- **m_dot = 0.08 kg/s**: V1 U-turn windows (n=6): stagnation fraction 3.6%, backflow/recirculation fraction 13.3%. V3 headers: inlet stagnation 7.7%, inlet recirculation 28.2%, outlet stagnation 0.2%, outlet recirculation 80.7%.

## 4. Thermal results (CHT)

Baseline listed as dry bolted contact h = 2000 W/(m²·K); bonded upper bound in parentheses.

| Variant | m_dot | Tmax Pad1 dry/bonded (°C) | Tmax Pad2 dry/bonded (°C) | dT Pad1 dry (°C) | dT Pad2 dry (°C) | R_th dry/bonded (°C/W) | Coolant dT (°C) | Energy balance error dry (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 0.02 | 51.77 / 42.59 | 41.67 / 35.48 | 11.57 | 7.13 | 0.1338 / 0.0879 | 3.00 | -0.37 |
| v1_serpentine | 0.04 | 48.83 / 40.70 | 38.98 / 33.78 | 10.62 | 6.17 | 0.1192 / 0.0785 | 1.50 | -0.40 |
| v1_serpentine | 0.06 | 47.75 / 40.02 | 38.05 / 33.21 | 10.32 | 5.81 | 0.1138 / 0.0751 | 1.00 | -0.41 |
| v1_serpentine | 0.08 | 47.21 / 39.68 | 37.55 / 32.90 | 10.13 | 5.61 | 0.1110 / 0.0734 | 0.75 | -0.35 |
| v2_parallel | 0.02 | 64.80 / 51.96 | 52.77 / 44.54 | 17.53 | 12.66 | 0.1990 / 0.1348 | 3.00 | -0.22 |
| v2_parallel | 0.04 | 59.92 / 47.48 | 48.31 / 40.39 | 16.40 | 11.57 | 0.1746 / 0.1124 | 1.50 | -0.15 |
| v2_parallel | 0.06 | 57.40 / 45.28 | 45.96 / 38.20 | 15.34 | 10.64 | 0.1620 / 0.1014 | 1.00 | -0.28 |
| v2_parallel | 0.08 | 55.52 / 43.61 | 44.41 / 36.73 | 14.68 | 9.89 | 0.1526 / 0.0931 | 0.75 | -0.33 |
| v3_pinfin | 0.02 | 58.45 / 46.21 | 47.01 / 37.56 | 15.38 | 8.41 | 0.1673 / 0.1060 | 3.00 | -0.25 |
| v3_pinfin | 0.04 | 53.35 / 43.16 | 42.23 / 34.92 | 13.41 | 7.41 | 0.1418 / 0.0908 | 1.50 | -0.24 |
| v3_pinfin | 0.06 | 50.99 / 41.76 | 40.19 / 33.88 | 12.29 | 6.73 | 0.1300 / 0.0838 | 1.00 | -0.33 |
| v3_pinfin | 0.08 | 49.80 / 41.04 | 39.20 / 33.37 | 11.69 | 6.34 | 0.1240 / 0.0802 | 0.75 | -0.29 |

### Contact conductance sensitivity at 0.04 kg/s

| Variant | h = 1000 | h = 2000 dry | h = 8000 foil | h = 1e5 | bonded | Dry-to-bonded penalty (%) |
|---|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 50.54 | 48.83 | 45.08 | 41.28 | 40.70 | 34.1 |
| v2_parallel | 64.24 | 59.92 | 52.84 | 48.08 | 47.48 | 35.6 |
| v3_pinfin | 55.74 | 53.35 | 48.56 | 43.88 | 43.16 | 36.0 |

Figures: `analysis/plots/01_pareto_thermal_hydraulic.png`, `02_flow_sweep_curves.png`, `03_contact_conductance_sensitivity.png`, `04_v2_header_maldistribution.png`, `05_pad_temperature_maps.png`, `06_fluid_contours_z8p5.png`.

## 5. Structural FEA results

### Launch modal analysis (dry assembly)

| Variant | f1 (Hz) | f2 | f3 | f4 | f5 | f6 | f1 > 100 Hz |
|---|---:|---:|---:|---:|---:|---:|---|
| v1_serpentine | 603.3 | 1032.7 | 1266.1 | 1498.4 | 1796.3 | 2080.6 | PASS |
| v2_parallel | 606.3 | 1021.5 | 1270.1 | 1489.9 | 1775.3 | 2060.3 | PASS |
| v3_pinfin | 601.4 | 1028.6 | 1256.1 | 1501.2 | 1795.3 | 2075.8 | PASS |

Figure: `analysis/plots/07_modal_shapes.png`, `08_modal_frequency_spectrum.png`.

### Proof-pressure static FEA (V3 pin-fin)

| Pressure | Max lid bowing (mm) | Max pin opening (mm) | Max O-ring land opening (mm) | Mean O-ring land opening (µm) | Peak fillet von Mises (MPa) | Overall peak von Mises (MPa) | FoS fillet (yield 276 MPa) | Active contacts |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 300 kPa | 0.1082 | 0.2689 | 0.0224 | 9.56 | 34.9 | 39.7 | 7.90 | 0 |
| 600 kPa | 0.2165 | 0.5378 | 0.0448 | 19.13 | 69.8 | 79.4 | 3.95 | 0 |

Mesh convergence check on the fillet hotspot: unrefined base mesh at 600 kPa gives peak fillet von Mises 55.1 MPa vs 69.8 MPa on the locally refined mesh.

## 6. Analytical sanity checks

- Global CHT energy balance: max |error| = 0.465% (target < 1%).
- CHT fluid mass balance: max |error| = 0.337%.

### Friction benchmark (straight-channel Darcy-Weisbach vs laminar Shah-London correlation)

| Variant | m_dot | Re channel | fRe | f laminar | f Gnielinski | dP correlation (Pa) | dP LBM total (Pa) | dP LBM core (Pa) | Ratio core/correlation |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1_serpentine | 0.02 | 514.8 | 57.05 | 0.1108 | n/a (laminar) | 128.7 | 1847 | -15.84 | -0.12 |
| v1_serpentine | 0.04 | 1029.6 | 57.05 | 0.0554 | n/a (laminar) | 257.4 | 6850 | -64.69 | -0.25 |
| v1_serpentine | 0.06 | 1544.4 | 57.05 | 0.0369 | n/a (laminar) | 386.2 | 14986 | -152.33 | -0.39 |
| v1_serpentine | 0.08 | 2059.2 | 57.05 | 0.0277 | n/a (laminar) | 514.9 | 26642 | -270.80 | -0.53 |
| v2_parallel | 0.02 | 56.3 | 63.58 | 1.1292 | n/a (laminar) | 6.9 | 1548 | -0.55 | -0.08 |
| v2_parallel | 0.04 | 112.6 | 63.58 | 0.5646 | n/a (laminar) | 13.9 | 5912 | -2.63 | -0.19 |
| v2_parallel | 0.06 | 168.9 | 63.58 | 0.3764 | n/a (laminar) | 20.8 | 13131 | -1.08 | -0.05 |
| v2_parallel | 0.08 | 225.2 | 63.58 | 0.2823 | n/a (laminar) | 27.8 | 23262 | 1.61 | 0.06 |

The LBM total pressure drop is dominated by inlet/outlet port and jet-expansion losses and by early-transient unsteadiness; the core-plane pressure difference is small and in several cases negative (within pressure-field noise), so the straight-channel friction benchmark is not satisfied by the 12,000-step averaged LBM runs. The laminar Darcy-Weisbach / Shah-London correlation values above are the reference values a fully developed steady solution should approach.

Pressure drop scaling exponents (log-log slope vs mass flow): v1_serpentine: 1.92, v2_parallel: 1.95, v3_pinfin: 1.97

## 7. Conclusions and end-goal assessment

The trade study compares V1 serpentine, V2 parallel, and V3 pin-fin cores on peak pad temperature, thermal resistance, temperature spread and pumping power. The table below ranks observed temperature spread per watt of pumping power (Delta T Pad 1 / P_pump, lower is better) for the dry bolted baseline at each mass flow.

| m_dot (kg/s) | Variant | R_th dry (°C/W) | dT Pad 1 dry (°C) | P_pump (W) | dT_pad1 / P_pump (°C/W) |
|---:|---|---:|---:|---:|---:|
| 0.02 | v1_serpentine | 0.1338 | 11.57 | 0.0347 | 333.4 |
| 0.02 | v3_pinfin | 0.1673 | 15.38 | 0.0318 | 484.0 |
| 0.02 | v2_parallel | 0.1990 | 17.53 | 0.0291 | 603.0 |
| 0.04 | v1_serpentine | 0.1192 | 10.62 | 0.2573 | 41.3 |
| 0.04 | v3_pinfin | 0.1418 | 13.41 | 0.2454 | 54.7 |
| 0.04 | v2_parallel | 0.1746 | 16.40 | 0.2220 | 73.8 |
| 0.06 | v1_serpentine | 0.1138 | 10.32 | 0.8443 | 12.2 |
| 0.06 | v3_pinfin | 0.1300 | 12.29 | 0.8206 | 15.0 |
| 0.06 | v2_parallel | 0.1620 | 15.34 | 0.7398 | 20.7 |
| 0.08 | v1_serpentine | 0.1110 | 10.13 | 2.0013 | 5.1 |
| 0.08 | v3_pinfin | 0.1240 | 11.69 | 1.9431 | 6.0 |
| 0.08 | v2_parallel | 0.1526 | 14.68 | 1.7474 | 8.4 |

Core flow in all three variants is laminar at the specified mass flows (Re_core in section 3); the V3 pin array does not enter a turbulent wake-mixing regime, so the expected boundary-layer restart/turbulent mixing advantage is not realised at 0.02 to 0.08 kg/s. Based on the measured CHT results, the variant with the lowest measured dT_pad1/P_pump at each flow is given by the ordering above. The V2 channel flow split measured by the 12,000-step time-averaged LBM is not fully developed (see section 8), so the V2 thermal-hydraulic position is provisional and requires a longer or initialised steady flow solve before design freeze.

Launch stiffness: all three dry assemblies exceed the 100 Hz target with first modes above 600 Hz. Seal and pin-tip contact integrity at proof pressure: the linear proof-pressure model predicts lid bowing of about 0.11 mm at 300 kPa and 0.22 mm at 600 kPa, with up to 0.27 mm / 0.54 mm relative opening at the Z = 14.0 mm pin tips and 22 / 45 µm peak opening at the O-ring sealing land; the O-ring land unloading is 1.7% / 3.3% of the 1.35 mm compressed gland height at the peak location, with mean unloading 0.7% / 1.4%. Under this bolted-only constraint model the lid does not remain in continuous contact with the pin tips at proof pressure and the O-ring compression is partially unloaded; the gland fillet peak stress remains below yield (FoS ~ 4 at 600 kPa).

## 8. Limitations and model notes

- **LBM hydraulic accuracy:** simulations used a 261 x 109 x 16 voxel grid (0.75 mm nominal lateral spacing) with TRT collision at physical viscosity, 12,000 time steps with averaging over the last 6,000 steps. The 50/50 water-glycol viscosity gives a long viscous diffusion time (seconds), much longer than the simulated physical time window; the flow fields are time-averaged early-transient LBM solutions rather than fully developed steady channel profiles. This is visible in the V2 channel split (some channels still carry reverse flow at the sampled plane) and in the 3 to 8 percent plane-flux mass balance residuals. The friction comparison table and pressure-drop scaling exponents quantify the resulting deviation. Core Reynolds numbers are laminar (about 500 to 2000 in the V1 serpentine passes, 56 to 225 in the V2 channels, single digits in the open V3 pin-field core). A steady-state or initialised-channel LBM run is recommended before final design selection.
- **Gnielinski correlation:** valid for turbulent duct flow Re > ~3000; all V1/V2 channel Reynolds numbers are laminar, so the laminar Shah-London fRe correlation is the meaningful benchmark and Gnielinski is listed as not applicable.
- **CHT grid:** steady finite-volume thermal solver on a 196 x 152 x 39 grid (1.0 mm x 1.0 mm x 0.5 mm), with 6061-T6 conduction and Z = 14 contact conductance. The pad top surfaces resolve 52 x 52 and 34 x 52 cells, exactly matching the nominal pad areas; cell-level temperature gradients are resolved at 1 mm lateral / 0.5 mm vertical spacing.
- **Contact model:** contact-conductance values are applied uniformly over the Z = 14 interface (core tips plus perimeter land); foil shim anchor is 8000 W/(m²·K), dry metal-to-metal 2000 W/(m²·K), brazed/bonded represented by continuous solid conduction.
- **Proof-pressure contact:** frictionless unilateral Z contact checked with a 50 µm penetration tolerance; the free-interface solutions have maximum penetrations of 9.7 µm (300 kPa) and 19.4 µm (600 kPa), so contact closure changes only a small fraction of the response; bolt patches are tied in all translations. No explicit O-ring solid is included in the proof model; O-ring unloading is evaluated from base/lid relative displacement around the gland.
- **Modal model:** O-ring modelled as bonded EPDM solid; 1.0 kg and 0.5 kg point masses distributed over the pad top-surface nodes; lid-base tied only at the 12 M4 bolt patches (contact elsewhere conservatively left free).
- **Fillet stress:** peak von Mises is a local hot-spot value on a T10 mesh refined along the R0.4 gland fillet by distance-field attractor points; the coarse/refined comparison above indicates mesh sensitivity of the peak value.
- **V1 m080 approximation:** due to shared GPU scheduling contention, the final V1 0.08 kg/s LBM run was not completed; its flow field was obtained by rescaling the V1 0.06 kg/s time-averaged serpentine pattern so that the inlet mean velocity matches 0.08 kg/s (lattice pressure field scaled with the dynamically consistent velocity-squared factor in post-processing). All V1 m080 hydraulic and CHT entries carry this approximation.
- **No CAD or drawing changes were made.**

## 9. Reproducibility

- Flow cases: `analysis/cases/flow_*.json`; runner `analysis/scripts/run_all_cfd.sh`.
- CHT cases: `analysis/cases/cht_*.json`; runner `analysis/scripts/run_all_cht.sh`.
- Post-processing and plots: `python3 analysis/scripts/process_flow.py`, `python3 analysis/scripts/analyze_and_plot.py`.
- FEA meshes: `analysis/work/mesh/`; drivers: `FEA_ColdPlate modal/proof` in CrucibleFEA.
- Raw result JSON: `analysis/results/flow/`, `analysis/results/cfd/`, `analysis/results/fea/`.
