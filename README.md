# Compact Spacecraft Avionics / Humanoid Compute Liquid Cold Plate

Parametric SolidCraft CAD assembly in millimeters and degrees. The project contains a locked master envelope and three internal core variants for Conjugate Heat Transfer (CHT) CFD and launch modal FEA comparison. No 2D engineering drawings have been produced.

## Deliverables

- `coldplate_master.sc`: empty-cavity master with base, lid, and O-ring.
- `variants/coldplate_v1_serpentine.sc`: 7-pass continuous serpentine core.
- `variants/coldplate_v2_parallel.sc`: 12 parallel channels with 12 mm headers.
- `variants/coldplate_v3_pinfin.sc`: 82 staggered cylindrical pin fins.
- `exports/<variant>/`: assembly, fluid-only, and full CHT STEP files.
- `screenshots/<variant>/`: four matched 1600 x 1200 PNG views.
- `docs/variant_comparison.md`: comparison table, mass data, verification evidence, and modeling decisions.
- `audit/verification.json`: machine-readable audit data.
- `scripts/`: reproducible SolidCraft command scripts and rebuild helper.

## Quick Start

Open `coldplate_master.sc` or any file under `variants/` in SolidCraft. Each variant contains exactly four bodies:

- `coldplate_base`: 6061-T6 aluminum base with lugs, port bosses, O-ring gland, and integral core.
- `coldplate_lid`: 6061-T6 aluminum lid with two raised thermal pads.
- `oring_seal`: compressed EPDM/Viton face seal.
- `fluid_domain`: watertight conformal coolant volume.

To rebuild from scripts in a headless shell, run `scripts/rebuild_all.sh`. It writes a reproducible build to `build/` and runs `scripts/check_build_metrics.py` against the locked volumes and bounding box. To regenerate the V2 and V3 core scripts, run `scripts/generate_core_scripts.py`.

## Variant Results

| Variant | Base (cm³) | Dry assembly (g) | Fluid (cm³) | Coolant (g) | Wetted area (cm²) | Checks |
|---|---:|---:|---:|---:|---:|---|
| `coldplate_v1_serpentine` | 179.088 | 706.628 | 97.151 | 103.466 | 377.491 | PASS |
| `coldplate_v2_parallel` | 187.945 | 730.541 | 88.295 | 94.034 | 454.038 | PASS |
| `coldplate_v3_pinfin` | 175.668 | 697.392 | 100.572 | 107.109 | 349.786 | PASS |

All variants have a 196.0 x 152.0 x 19.5 mm overall bounding box, closed watertight solids, one connected fluid body, and zero volume interference across all six body pairs. See `docs/variant_comparison.md` for full details.

## Geometry Basis

- X-Y origin is the center of the 160 x 120 mm footprint. Z = 0 is the flat base bottom.
- Base height is 14.0 mm. Lid spans Z = 14.0 to 18.0. Raised pads reach Z = 19.5.
- The fluid cavity is 122 x 82 x 11 mm with R5 corners, Z = 3.0 to 14.0.
- Inlet boss and Ø6 bore are on the -X face at Y = -36, Z = 7.25. Outlet boss and bore are on the +X face at Y = +36, Z = 7.25.
- Four Y-edge lugs are centered at (+/-64, +/-68), 16 mm wide, R8 tip to Y = +/-76, 8 mm tall, with Ø5.5 M5 clearance holes.
- The O-ring gland is a continuous rounded-rectangle groove at X = +/-65.5, Y = +/-45.5, R6.0 centerline, 2.4 wide x 1.35 deep, with R0.4 bottom root fillets.
- The O-ring is a compressed horizontal stadium, 1.80 mm radial width x 1.35 mm tall, with 0.30 mm clearance per side.
- The 12 M4 positions are at X = +/-72, Y = +/-52 and X = +/-72, Y = 0. Base holes are Ø3.3 x 9.0 blind; lid holes are Ø4.5 through.
- No separate M4 bolt solids are modeled. Fastening is represented by the hole pattern.

## Verification Summary

- SolidCraft MCP `measure` and `body_topology` were run on all four bodies in every variant.
- `inspect.interference` checked all six body pairs per variant and returned zero interferences.
- Base and lid hole audits match the required counts, diameters, and depths.
- Core aluminum volume matches analytic values to 0.001 mm³ for all three cores.
- The three assembled screenshots are byte-identical, confirming an identical outer envelope and camera.
- STEP solid counts are 3 for assembly, 1 for fluid, and 4 for the full CHT file.

## Directory Map

| Path | Contents |
|---|---|
| `coldplate_master.sc` | Locked master SolidCraft design |
| `variants/` | Three parametric SolidCraft variant files |
| `exports/` | STEP exports per variant |
| `screenshots/` | Matched PNG renders per variant |
| `scripts/` | Master, core, fluid, screenshot visibility, and rebuild scripts |
| `audit/` | Verification metrics in JSON |
| `docs/` | Variant comparison and engineering record |
