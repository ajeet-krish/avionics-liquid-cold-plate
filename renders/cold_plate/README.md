# Cold Plate Studio Render Suite

Headless Blender studio renders of the locked Compact Avionics Liquid Cold Plate, built with the reusable [`scripts/studio_base.py`](../../scripts/studio_base.py) framework and staged by [`scripts/render_cold_plate.py`](../../scripts/render_cold_plate.py). No CAD geometry is modified. Render-only hardware props (12 M4 socket-head screws and two compression collars) live in Blender's `Studio_Props` collection.

## Outputs

| File | Shot | Resolution | Preset |
|---|---|---|---|
| `01_hero_assembled.png` | Closed pin-fin assembly, 3/4 hero from inlet corner | 2400 x 1800 | `dark_studio` |
| `01_hero_assembled_1x1.png` | Same hero reframed for square card | 1920 x 1920 | `dark_studio` |
| `01_hero_assembled_16x9.png` | Same hero reframed for wide banner | 2560 x 1440 | `dark_studio` |
| `02_clear_lid_pinfin.png` | Acrylic clear lid over pin-fin array with sapphire coolant gradient | 2400 x 1800 | `dark_studio` |
| `03_three_variants_open.png` | Serpentine, Parallel, Pin-Fin open baseplates, lids removed | 2560 x 1440 | `light_editorial` |
| `04_exploded_pinfin.png` | Exploded pin-fin stack, crimson O-ring, coolant slug, fittings pulled out | 2400 x 1800 | `dark_studio` |
| `05_parts/part_pinfin_macro.png` | 85 mm f/5.6 macro over pin array and inlet plenum | 2400 x 1800 | `dark_studio` |
| `05_parts/part_serpentine_base.png` | Isolated serpentine baseplate and seal groove | 2400 x 1800 | `dark_studio` |
| `05_parts/part_parallel_base.png` | Isolated parallel manifold baseplate, matched camera | 2400 x 1800 | `dark_studio` |

Every PNG is 8-bit lossless RGB and has a WebP quality 90 copy beside it. `manifest.json` records render settings, camera framing, materials, resolutions, and file sizes. Running with `--preview` writes low resolution proofs into `_previews/`; they are not part of the release set.

## Commands

```bash
# Full suite with 256 samples, 0.012 adaptive threshold, OIDN Albedo+Normal
blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot all

# One shot
blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot 01

# Fast preview into renders/cold_plate/_previews/
blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot 02 --preview
```

Shot tokens: `01` / `hero`, `02` / `clear`, `03` / `compare`, `04` / `exploded`, `05` / `parts`, `pinfin_macro`, `serpentine_base`, `parallel_base`.

## Scene Design

- **Render engine:** Cycles on Apple Silicon Metal GPU, 256 samples, adaptive sampling threshold 0.012, OpenImageDenoise with Albedo + Normal input passes.
- **Color:** AgX view transform, Medium High Contrast look, sRGB display, exposure 0.
- **Cameras:** auto-framed from world-space bounding boxes. The hero renders fill 76 percent of viewport height with 50 mm; part shots use 85 mm at f/5.6 to f/8; exploded and comparison use 42 mm and 40 mm. The 3-up row is width-constrained at 90 percent of image width because three 196 mm baseplates cannot fill 76 percent of a 16:9 height without cropping.
- **Iteration:** all 9 outputs render as 2400 x 1800 or 2560 x 1440 as listed, with per-shape auto-framing for the two alternate hero shapes.

## Materials Used

| Part | Material |
|---|---|
| `coldplate_base` | `al_7075_satin` (bead-blasted satin aluminum) |
| `coldplate_lid` assembled | `anodized_dark_slate` |
| `coldplate_lid` reveal | `acrylic_clear_lid` |
| `oring_seal` hero | `silicone_charcoal` |
| `oring_seal` reveal and exploded | `silicone_crimson` (bright elastomer derivative) |
| `fluid_domain` | `fluid_sapphire_glass` with teal to sapphire to orange absorption and subtle emission gradient along X |
| Inlet collar prop | `anodized_teal` |
| Outlet collar prop | `anodized_signal_orange` |
| Bolt prop | `steel_17_4ph_polished` |

The 3-topology comparison uses bare open baseplates only (no lid, O-ring, fluid, fittings, or bolts), all `al_7075_satin`, identical orientation, centers at X = -222, 0, +222 mm (26 mm clear gaps), Y = 0, Z = 0. Serpentine is left, Parallel is center, Pin-Fin is right.

## Studio Base Framework

`scripts/studio_base.py` provides:

- `configure_render()` for Cycles Metal, AgX, OIDN, 256 samples, and transparent film.
- `build_material_library()` returning the 14 requested PBR keys plus the `silicone_crimson` O-ring derivative.
- `fluid_with_gradient()` to rebuild the sapphire fluid with the thermal gradient.
- `build_studio("dark_studio" | "light_editorial", camera_azimuth_deg=..., raking=..., catchlight=...)` for the seamless cyclorama and camera-relative three-point plus dual-rim rig (5600 K key, 6500 K rims, 4200 K fill, optional low-angle catchlight).
- `frame_camera(...)` for exact world-space bbox auto-framing, optional orthographic mode, and f/5.6 to f/8 depth of field.
- `render_still(..., transparent=True)` for `film_transparent = True` RGBA PNG cutouts, with the cyclorama hidden automatically and WebP alpha preserved.
- `convert_png_to_webp()` using `cwebp` quality 90, method 6.

## Verification Notes

- Blender version used: 5.2.3 LTS (bpy API kept compatible with Blender 4.x look names via fallbacks).
- Hardware: Apple M5, 10-core GPU, 16 GB unified memory, Metal 4.
- CAD source files remain untouched; the rendered geometry comes from `exports/<variant>/<variant>_assembly.glb`.
- Studio props are Blender-only, procedurally generated, and not exported back to CAD.
- Transparent cutout path verified separately at 480 x 360 with 16 samples: RGBA PNG had transparent corners (alpha 0 to 255) and the WebP copy preserved the alpha channel while hiding the cyclorama.
- Final suite runtime: 10.5 minutes for the 9 PNG plus 9 WebP outputs on the Metal GPU; each final image used 256 samples and adaptive threshold 0.012.
