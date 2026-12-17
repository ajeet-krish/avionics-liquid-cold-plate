# Avionics Liquid Cold Plate: Variant Comparison

Last updated: 2026-12-17

## Purpose

Parametric comparison study of three internal core variants for a Compact Spacecraft Avionics / Humanoid Compute Liquid Cold Plate. All variants share an identical outer envelope, lid, O-ring seal, mounting lugs, port bosses, and fastener hole pattern. Only the internal core inside the 122 x 82 x 11 mm cavity changes.

Revision B geometry is audited and locked at this point. The locked V3 pin-fin assembly and its two CNC parts are released in a 3-sheet ASME Y14.5-2018 A3 drawing package under `drawings/`.

## Locked Envelope

| Feature | Value |
|---|---|
| Plate footprint | 160.0 x 120.0 mm, R8.0 vertical corners |
| Base height | 14.0 mm, Z = 0 to 14.0 |
| Lid | 4.0 mm thick, Z = 14.0 to 18.0, flat underside |
| Raised pads | Z = 18.0 to 19.5, Pad 1 52 x 52 at (-26, 0), Pad 2 34 x 52 at (+34, 0), R3 corners |
| Cavity | 122.0 x 82.0 x 11.0 mm, R2.5 corners, Z = 3.0 to 14.0 |
| Ports | Ø6.0 bores at (Y = -35, Z = 7.25) inlet on -X and (Y = +35, Z = 7.25) outlet on +X, X = +/-98 to +/-61 |
| O-ring gland | Centerline X = +/-65.5, Y = +/-45.5, R6.0, 2.4 wide x 1.35 deep, R0.4 root fillets |
| O-ring body | Compressed stadium 1.80 radial x 1.35 tall, 0.30 mm radial clearance per side |
| Mounting lugs | 4 ears at (+/-64, +/-68), 16 mm wide, R8 tip to Y = +/-76, 8.0 mm tall, M5 clearance Ø5.5, R2 root blends |
| M4 fasteners | 12 places at X = +/-72, Y = +/-52 and X = +/-72, Y = 0. Base Ø3.3 x 9.0 blind, lid Ø4.5 through |
| Overall assembly bbox | X = 196.0 mm, Y = 152.0 mm, Z = 19.5 mm, from (-98, -76, 0) to (+98, +76, 19.5) |

## Variant Summary

| Check or Metric | V1 Serpentine | V2 Parallel | V3 Pin-Fin |
|---|---|---|---|
| Core description | 7 passes, 6 baffles with R1 tips | 12 channels, 11 fins with R1 ends, 12 mm headers | 98 staggered pins Ø4.0, 11 mm headers |
| Watertight solids (4 of 4) | PASS | PASS | PASS |
| Fluid domain single connected body | PASS | PASS | PASS |
| Pairwise volume interference (6 pairs) | PASS, 0 interfere | PASS, 0 interfere | PASS, 0 interfere |
| `coldplate_base` volume (cm³) | 178.918 | 187.774 | 177.709 |
| `coldplate_lid` volume (cm³) | 82.200 | 82.200 | 82.200 |
| Dry assembly mass (g) | 706.168 | 730.081 | 702.904 |
| `fluid_domain` volume (cm³) | 97.322 | 88.465 | 98.531 |
| Wet coolant mass (g) | 103.648 | 94.215 | 104.935 |
| Wetted convective area (cm²) | 378.209 | 454.755 | 368.599 |
| Overall bbox X x Y x Z (mm) | 196.0 x 152.0 x 19.5 | 196.0 x 152.0 x 19.5 | 196.0 x 152.0 x 19.5 |

## Mass Breakdown

| Component | Density (g/cm³) | V1 mass (g) | V2 mass (g) | V3 mass (g) |
|---|---|---|---|---|
| `coldplate_base` | 2.700 | 483.079 | 506.991 | 479.814 |
| `coldplate_lid` | 2.700 | 221.940 | 221.940 | 221.940 |
| `oring_seal` (0.884 cm³) | 1.300 | 1.150 | 1.150 | 1.150 |
| Dry assembly total | mixed | 706.168 | 730.081 | 702.904 |
| Coolant 50/50 water-glycol | 1.065 | 103.648 | 94.215 | 104.935 |

## Fluid and Core Verification

| Quantity | V1 Serpentine | V2 Parallel | V3 Pin-Fin |
|---|---|---|---|
| Fluid total surface area (mm²) | 37877.420 | 45532.075 | 36916.464 |
| Minus port end caps, 2 x pi x 3.0² (mm²) | 56.549 | 56.549 | 56.549 |
| Wetted convective area (mm²) | 37820.872 | 45475.526 | 36859.915 |
| Core added aluminum volume (mm³) | 14755.673 | 23612.133 | 13546.548 |
| Analytic core volume (mm³) | 14755.673 | 23612.133 | 13546.548 |

The core volume added to `coldplate_base` matches the analytic value to 0.001 mm³ for all three variants. This confirms the intended core geometry: 6 serpentine baffles, 11 parallel fins, or 98 pins.

`fluid_domain` volume is the cavity plus the two port stalks minus the active core. Each variant was built by subtracting the finished `coldplate_base` from the cavity and stalk union, so the fluid boundary is conformal to the actual core and excludes the O-ring groove.

## Detailed Verification Evidence

1. SolidCraft MCP `measure` on all bodies for each variant: all 4 bodies closed, one shell each, expected bounding boxes.
2. SolidCraft MCP `body_topology` on all 4 bodies for each variant. Key surface counts:
   - V1 base: 204 faces, 489 edges. V1 fluid: 26 plane faces, 15 cylinder faces, 41 measured faces.
   - V2 base: 243 faces, 573 edges. V2 fluid: 30 plane faces, 39 cylinder faces, 69 measured faces.
   - V3 base: 373 faces, 702 edges. V3 fluid: 8 plane faces, 104 cylinder faces, 112 measured faces. The base cylinder audit found 98 pin cylinders, 56 in the 7 columns of 8 and 42 in the 6 staggered columns of 7, all at Z = 3.0 to 14.0.
3. SolidCraft MCP `inspect.interference` with all 4 bodies: 6 candidate pairs, 0 interferences for every variant. This includes `fluid_domain` against `coldplate_base`, `coldplate_lid`, and `oring_seal`.
4. Base hole audit: 2 port bores Ø6.0, 12 M4 tap holes Ø3.3 x 9.0 blind, 4 M5 lug holes Ø5.5 through. Lid hole audit: 12 M4 clearance holes Ø4.5 through, 8 M3 pad holes Ø2.5 x 3.5 blind.
5. The assembled screenshots for V1, V2, and V3 are byte-identical (same MD5), confirming that the outer envelope, materials, visibility, and camera are identical across variants.
6. `scripts/rebuild_all.sh` rebuilds the master and all three variants from the checked-in JSON scripts. `scripts/check_build_metrics.py` confirms body counts, closed solids, volumes within 0.02 mm³, and assembly bounding box.

## Screenshot Set

All images are 1600 x 1200 PNG, captured with the same camera definitions for every variant.

- `screenshots/<variant>/<variant>_iso_assembled.png`: external 3/4 view. `fluid_domain` hidden. Shows raised pads, 12 M4 holes, 4 M5 lug holes, lugs, and both Z-flow bosses.
- `screenshots/<variant>/<variant>_open_top_iso.png`: lid and fluid hidden. Shows the internal core and the O-ring seated in the gland.
- `screenshots/<variant>/<variant>_section_xz.png`: XZ section at Y = -35 mm through the inlet bore, keeping the +Y side. Shows the port-to-cavity entry, O-ring gland cross-sections, and the Z = 14.0 mating plane.
- `screenshots/<variant>/<variant>_fluid_domain_iso.png`: fluid body isolated. Shows inlet and outlet stalks, core cutouts, and absence of any O-ring leakage volume.

## Export Inventory

Each variant folder under `exports/<variant>/` contains:

- `<variant>_assembly.step`: `coldplate_base`, `coldplate_lid`, `oring_seal` (3 solids).
- `<variant>_fluid.step`: `fluid_domain` alone (1 solid).
- `<variant>_cht_full.step`: all 4 bodies in one shared coordinate frame (4 solids).

The released Rev B2 V3 drawing package under `drawings/` contains:

- `CP-101-ASSY_revB2.scdwg`, `.pdf`, `.png`: assembly sheet, top view 0.75:1, Section A-A 1:1 at Y = -35.0, iso 0.6:1, balloons 1/2/3, BOM, and assembly notes.
- `CP-101-001_revB2.scdwg`, `.pdf`, `.png`: coldplate base, top view 0.75:1, Section B-B 1:1 at Y = -35.0, circular Detail C callout and 3:1 detail, full dimensions, and GD&T.
- `CP-101-002_revB2.scdwg`, `.pdf`, `.png`: coldplate lid, top view 0.75:1, Section D-D 1.5:1 at Y = +21.0, iso 0.5:1, plate-edge datums, pad GD&T, and manufacturing notes.
- `coldplate_v3_drawing_package_revB2.pdf`: combined 3-sheet vector PDF.
- `drawings/archive/revB/`: prior Rev B drawing sheets and combined PDF.

Each native `.scdwg` references `variants/coldplate_v3_pinfin.sc` through a relative source path.

## Modeling Decisions Applied

- Lugs use a 16 mm wide straight ear with an R8 semicircular tip centered on the M5 bolt.
- O-ring is a compressed stadium 1.80 x 1.35 mm, tangent to the groove floor and lid underside.
- No separate M4 bolt solids are modeled, per the 3 plus 1 body specification. M4 fastening is represented by the 12 blind tap holes and 12 clearance holes.
- Finishing chamfers, 0.6 mm, are on the lid top outer perimeter, base bottom outer perimeter, four lug top rims, and both pad top rims. All Z = 14 seam edges, hole rims, sealing land, and internal fluid edges remain sharp.
- R1 round baffle and fin tips reach the exact nominal X coordinates, preserving 10.0 mm serpentine U-turns and 12.0 mm headers.
- Revision B changes the cavity corner radius to R2.5 and moves both port centerlines to Y = +/-35.0 while keeping the 122 x 82 x 11 mm cavity and outer envelope unchanged.
- Revision B extends the V3 pin field with two outer columns at X = +/-48, 8 pins each at Y = -35, -25, -15, -5, +5, +15, +25, +35. The 7 columns of 8 and 6 staggered columns of 7 give 98 pins and 11.0 mm headers.
- The lid is bolted to the base by 12 M4 screws at 2.2 Nm. Apply a thin bolted lid-to-fin thermal interface material (TIM) at the V3 pin-top and cavity perimeter land contact surfaces before final lid torque; keep the O-ring gland and sealing land free of TIM.
- Wetted area includes all fluid walls except the two circular port end caps at X = +/-98. The Z = 14 fluid top plane is included because it is wetted by coolant against the lid underside.
