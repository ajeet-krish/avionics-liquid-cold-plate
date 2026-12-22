"""Staged studio render suite for the avionics liquid cold plate.

Run through Blender headless, for example:
    blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot 01
    blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot all
    blender -b --factory-startup --python scripts/render_cold_plate.py -- --shot 01 --preview

The script never edits CAD files. It imports the exported assembly GLBs,
replaces their materials with the studio_base procedural library, adds
render-only hardware props (socket-head bolts and port compression collars)
in a Studio_Props collection, and renders the staged portfolio suite into
renders/cold_plate/.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import studio_base as sb  # noqa: E402

EXPORT_DIR = PROJECT_ROOT / "exports"
DEFAULT_OUT = PROJECT_ROOT / "renders" / "cold_plate"

VARIANT_FILES = {
    "serpentine": EXPORT_DIR
    / "coldplate_v1_serpentine"
    / "coldplate_v1_serpentine_assembly.glb",
    "parallel": EXPORT_DIR
    / "coldplate_v2_parallel"
    / "coldplate_v2_parallel_assembly.glb",
    "pinfin": EXPORT_DIR / "coldplate_v3_pinfin" / "coldplate_v3_pinfin_assembly.glb",
}

# Locked Rev B geometry positions, in meters, from build/master_eval.json.
BOLT_XY_MM = [
    (-72.0, -52.0),
    (-36.0, -52.0),
    (0.0, -52.0),
    (36.0, -52.0),
    (72.0, -52.0),
    (-72.0, 0.0),
    (72.0, 0.0),
    (-72.0, 52.0),
    (-36.0, 52.0),
    (0.0, 52.0),
    (36.0, 52.0),
    (72.0, 52.0),
]
BOLT_SEAT_Z = 0.018  # lid top surface at Z = 18.0 mm
PORT_Z = 0.00725
PORT_Y_INLET = -0.035
PORT_Y_OUTLET = 0.035
COLLAR_CENTER_X = 0.0882  # collar spans boss from 80.5 to 95.9 mm

SHOT_ALIASES = {
    "01": "01",
    "hero": "01",
    "02": "02",
    "clear": "02",
    "reveal": "02",
    "03": "03",
    "compare": "03",
    "variants": "03",
    "04": "04",
    "exploded": "04",
    "macro": "pinfin_macro",
    "pinfin_macro": "pinfin_macro",
    "part_pinfin_macro": "pinfin_macro",
    "serpentine_base": "serpentine_base",
    "part_serpentine_base": "serpentine_base",
    "parallel_base": "parallel_base",
    "part_parallel_base": "parallel_base",
    "05": "05",
    "parts": "05",
    "all": "all",
}
SHOT_ORDER = [
    "01",
    "02",
    "03",
    "04",
    "pinfin_macro",
    "serpentine_base",
    "parallel_base",
]


# ---------------------------------------------------------------------------
# Mesh helpers for render-only Studio_Props
# ---------------------------------------------------------------------------


def _relink(obj: bpy.types.Object, collection: bpy.types.Collection) -> None:
    for coll in list(obj.users_collection):
        coll.objects.unlink(obj)
    collection.objects.link(obj)


def _recalc_normals(mesh: bpy.types.Mesh) -> None:
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def _smooth_by_angle(mesh: bpy.types.Mesh, angle_deg: float) -> None:
    for poly in mesh.polygons:
        poly.use_smooth = True
    try:
        mesh.set_sharp_from_angle(angle=math.radians(angle_deg))
    except Exception:
        pass


def _add_bevel_modifier(
    obj: bpy.types.Object, width_mm: float, segments: int = 2, angle_deg: float = 32.0
) -> None:
    mod = obj.modifiers.new("EdgeBevel", "BEVEL")
    mod.width = width_mm * sb.MM
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    try:
        mod.harden_normals = True
    except Exception:
        pass
    try:
        mod.use_clamp_overlap = True
    except Exception:
        pass


def _collar_mesh(name: str, collection: bpy.types.Collection):
    """Annular compression collar around each port boss, axis along local X."""
    segs = 96
    bore_r = 6.35 * sb.MM
    # (local x in mm, outer radius or half across flats in mm, shape)
    sections = [
        (-7.7, 7.0, "hex"),
        (-7.0, 7.8, "hex"),
        (-0.6, 7.8, "hex"),
        (0.0, 7.4, "hex"),
        (0.6, 7.4, "round"),
        (1.4, 7.6, "round"),
        (2.2, 6.9, "round"),
        (6.4, 6.9, "round"),
        (7.7, 7.35, "round"),
    ]
    verts: list[tuple[float, float, float]] = []
    outer_rings: list[list[int]] = []
    inner_rings: list[list[int]] = []

    def hex_radius(theta: float, half_af: float) -> float:
        local = ((theta + math.pi / 6.0) % (math.pi / 3.0)) - math.pi / 6.0
        return half_af / math.cos(local)

    for x_mm, size_mm, shape in sections:
        x = x_mm * sb.MM
        size = size_mm * sb.MM
        outer = []
        inner = []
        for j in range(segs):
            theta = 2.0 * math.pi * j / segs
            if shape == "hex":
                r_out = hex_radius(theta, size)
            else:
                r_out = size
            outer.append(len(verts))
            verts.append((x, r_out * math.cos(theta), r_out * math.sin(theta)))
            inner.append(len(verts))
            verts.append((x, bore_r * math.cos(theta), bore_r * math.sin(theta)))
        outer_rings.append(outer)
        inner_rings.append(inner)

    faces: list[tuple[int, int, int, int]] = []
    for i in range(len(sections) - 1):
        oa, ob = outer_rings[i], outer_rings[i + 1]
        ia, ib = inner_rings[i], inner_rings[i + 1]
        for j in range(segs):
            j2 = (j + 1) % segs
            faces.append((oa[j], oa[j2], ob[j2], ob[j]))
            faces.append((ia[j2], ia[j], ib[j], ib[j2]))
    # End caps: front at section 0 and back at last section.
    for j in range(segs):
        j2 = (j + 1) % segs
        faces.append(
            (
                outer_rings[0][j],
                inner_rings[0][j],
                inner_rings[0][j2],
                outer_rings[0][j2],
            )
        )
        faces.append(
            (
                outer_rings[-1][j2],
                inner_rings[-1][j2],
                inner_rings[-1][j],
                outer_rings[-1][j],
            )
        )

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    _recalc_normals(mesh)
    _smooth_by_angle(mesh, 30.0)
    return mesh


def _collar_object(
    name: str,
    mesh: bpy.types.Mesh,
    location,
    collection,
    material,
    rotation_z: float = 0.0,
):
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = Vector(location)
    obj.rotation_euler = (0.0, 0.0, rotation_z)
    sb.assign_material(obj, material)
    _add_bevel_modifier(obj, 0.35, segments=2, angle_deg=30.0)
    return obj


def _screw_mesh(name: str, collection: bpy.types.Collection):
    """M4 socket-head cap screw, head underside at local Z = 0, head up +Z."""
    segs = 48
    # (z in mm, radius in mm), upward from tip to head top.
    profile = [
        (-14.0, 1.7),
        (-13.5, 2.0),
        (-0.5, 2.0),
        (0.0, 3.5),
        (3.0, 3.5),
        (3.4, 3.1),
    ]
    verts: list[tuple[float, float, float]] = []
    rings: list[list[int]] = []
    for z_mm, r_mm in profile:
        z = z_mm * sb.MM
        r = r_mm * sb.MM
        ring = []
        for j in range(segs):
            theta = 2.0 * math.pi * j / segs
            ring.append(len(verts))
            verts.append((r * math.cos(theta), r * math.sin(theta), z))
        rings.append(ring)

    faces = []
    for i in range(len(rings) - 1):
        ra, rb = rings[i], rings[i + 1]
        for j in range(segs):
            j2 = (j + 1) % segs
            faces.append((ra[j], ra[j2], rb[j2], rb[j]))
    bottom_center = len(verts)
    verts.append((0.0, 0.0, profile[0][0] * sb.MM))
    top_center = len(verts)
    verts.append((0.0, 0.0, profile[-1][0] * sb.MM))
    for j in range(segs):
        j2 = (j + 1) % segs
        faces.append((bottom_center, rings[0][j2], rings[0][j]))
        faces.append((top_center, rings[-1][j], rings[-1][j2]))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    _recalc_normals(mesh)

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)

    # Hex socket recess cut from the head top with an exact boolean.
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=6,
        radius=1.82 * sb.MM,
        depth=2.8 * sb.MM,
        location=(0.0, 0.0, 2.65 * sb.MM),
    )
    cutter = bpy.context.active_object
    cutter.name = "socket_cutter_tmp"
    _relink(cutter, collection)
    mod = obj.modifiers.new("SocketCut", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    try:
        mod.solver = "EXACT"
    except Exception:
        pass
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    cutter.select_set(False)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    cutter_mesh = cutter.data
    bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.meshes.remove(cutter_mesh)

    _smooth_by_angle(mesh, 32.0)
    return mesh


def _add_props(collection: bpy.types.Collection, mats: dict[str, bpy.types.Material]):
    """Create collars and bolts at assembled positions, return prop handles."""
    props: dict[str, object] = {}

    collar_mesh_inlet = _collar_mesh("fitting_inlet_mesh", collection)
    collar_mesh_outlet = _collar_mesh("fitting_outlet_mesh", collection)
    inlet = _collar_object(
        "fitting_inlet",
        collar_mesh_inlet,
        (-COLLAR_CENTER_X, PORT_Y_INLET, PORT_Z),
        collection,
        mats["anodized_teal"],
        rotation_z=math.pi,
    )
    outlet = _collar_object(
        "fitting_outlet",
        collar_mesh_outlet,
        (COLLAR_CENTER_X, PORT_Y_OUTLET, PORT_Z),
        collection,
        mats["anodized_signal_orange"],
    )
    props["inlet"] = inlet
    props["outlet"] = outlet

    screw_mesh = _screw_mesh("m4_socket_head_mesh", collection)
    # Assign material on shared mesh data once.
    screw_mesh.materials.clear()
    screw_mesh.materials.append(mats["steel_17_4ph_polished"])
    for poly in screw_mesh.polygons:
        poly.material_index = 0
    bolts = []
    for i, (x_mm, y_mm) in enumerate(BOLT_XY_MM):
        obj = bpy.data.objects.new(f"m4_bolt_{i:02d}", screw_mesh)
        collection.objects.link(obj)
        obj.location = (x_mm * sb.MM, y_mm * sb.MM, BOLT_SEAT_Z)
        _add_bevel_modifier(obj, 0.22, segments=2, angle_deg=32.0)
        bolts.append(obj)
    props["bolts"] = bolts
    return props


def _props_collection(scene: bpy.types.Scene, preset: str) -> bpy.types.Collection:
    name = f"Studio_Props_{preset}"
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        scene.collection.children.link(coll)
    return coll


# ---------------------------------------------------------------------------
# Scene loading helpers
# ---------------------------------------------------------------------------


def _fresh_runtime():
    sb.reset_scene()
    render_info = sb.configure_render()
    mats = sb.build_material_library()
    return render_info, mats


def _import_variant(variant: str, coll: bpy.types.Collection | None = None):
    return sb.import_glb(VARIANT_FILES[variant], flatten=True, collection=coll)


def _delete_objects(objs):
    for obj in objs:
        if obj is not None and obj.name in bpy.data.objects:
            bpy.data.objects.remove(obj, do_unlink=True)


def _set_fluid_gradient(mats, *, emission: float = 0.12, density: float = 55.0):
    mat = sb.fluid_with_gradient(
        mats["fluid_sapphire_glass"],
        inlet_hex="#0fa3b1",
        outlet_hex="#e85a1c",
        x_min=-0.098,
        x_max=0.098,
        emission_strength=emission,
        density=density,
    )
    mats["fluid_sapphire_glass"] = mat
    return mat


def _scale_res(res: tuple[int, int], preview: bool, scale: float) -> tuple[int, int]:
    if not preview:
        return (int(res[0]), int(res[1]))
    return (max(64, int(round(res[0] * scale))), max(64, int(round(res[1] * scale))))


def _relpath(path: Path | str | None) -> str | None:
    if path is None:
        return None
    try:
        return str(Path(path).resolve().relative_to(PROJECT_ROOT))
    except Exception:
        return str(path)


def _render_entry(
    *,
    rig: sb.StudioRig,
    camera: bpy.types.Object,
    cam_info: dict,
    png_path: Path,
    webp_path: Path | None,
    resolution: tuple[int, int],
    samples: int,
    preset: str,
    shot_id: str,
    role: str,
    title: str,
    transparent: bool = False,
    preview: bool = False,
    hide_objects=None,
) -> dict:
    result = sb.render_still(
        rig,
        camera,
        png_path,
        resolution,
        webp_path=None if (preview or webp_path is None) else webp_path,
        transparent=transparent,
        samples=samples,
        hide_objects=hide_objects,
    )
    entry = {
        "shot": shot_id,
        "role": role,
        "title": title,
        "preset": preset,
        "resolution": [int(resolution[0]), int(resolution[1])],
        "samples": int(samples),
        "transparent": bool(transparent),
        "camera": {
            "lens_mm": cam_info.get("lens"),
            "fstop": cam_info.get("fstop"),
            "distance_m": round(cam_info.get("distance", 0.0), 4),
            "width_fill": round(cam_info.get("width_fill", 0.0), 4),
            "height_fill": round(cam_info.get("height_fill", 0.0), 4),
        },
        "png": _relpath(result.get("png")),
        "webp": _relpath(result.get("webp")),
        "png_bytes": result.get("png_bytes"),
        "webp_bytes": result.get("webp_bytes"),
        "elapsed_s": result.get("elapsed_s"),
    }
    print(
        f"[{shot_id}] rendered {role} {resolution[0]}x{resolution[1]} in {result['elapsed_s']}s",
        flush=True,
    )
    return entry


# ---------------------------------------------------------------------------
# Shot builders
# ---------------------------------------------------------------------------


def shot_01_hero(args, preview: bool, samples: int) -> tuple[list[dict], dict]:
    render_info, mats = _fresh_runtime()
    scene = bpy.context.scene
    rig = sb.build_studio(
        "dark_studio",
        camera_azimuth_deg=225.0,
        target=(0.0, 0.0, 0.025),
        catchlight=False,
    )
    coll = _props_collection(scene, "dark_studio")
    objs = _import_variant("pinfin")
    base, lid, oring, fluid = (
        objs["coldplate_base"],
        objs["coldplate_lid"],
        objs["oring_seal"],
        objs["fluid_domain"],
    )
    sb.assign_material(base, mats["al_7075_satin"])
    sb.assign_material(lid, mats["anodized_dark_slate"])
    sb.assign_material(oring, mats["silicone_charcoal"])
    fluid.hide_render = True
    props = _add_props(coll, mats)
    framing = [base, lid, oring, props["inlet"], props["outlet"]] + props["bolts"]

    hero_shapes = [
        ("01_hero_assembled", (2400, 1800), 40.0, 50.0),
        ("01_hero_assembled_1x1", (1920, 1920), 55.0, 50.0),
        ("01_hero_assembled_16x9", (2560, 1440), 38.0, 50.0),
    ]
    entries = []
    out_dir = Path(args.out_dir)
    for stem, res, elev, lens in hero_shapes:
        rres = _scale_res(res, preview, args.scale)
        cam, cinfo = sb.frame_camera(
            rig,
            framing,
            resolution=rres,
            lens=lens,
            azimuth_deg=225.0,
            elevation_deg=elev,
            fill_height=0.76,
            max_width=0.90,
            fstop=8.0,
            focus_point=(0.0, 0.0, 0.020),
            name=f"Camera_{stem}",
        )
        png = out_dir / f"{stem}.png"
        webp = None if (preview or args.no_webp) else out_dir / f"{stem}.webp"
        entries.append(
            _render_entry(
                rig=rig,
                camera=cam,
                cam_info=cinfo,
                png_path=png,
                webp_path=webp,
                resolution=rres,
                samples=samples,
                preset="dark_studio",
                shot_id="01",
                role=stem,
                title="Hero 3/4 assembled cold plate",
                preview=preview,
            )
        )
    meta = {
        "render": render_info,
        "preset": "dark_studio",
        "materials": {
            "coldplate_base": "al_7075_satin",
            "coldplate_lid": "anodized_dark_slate",
            "oring_seal": "silicone_charcoal",
            "fitting_inlet": "anodized_teal",
            "fitting_outlet": "anodized_signal_orange",
            "bolts": "steel_17_4ph_polished",
        },
        "hidden": ["fluid_domain"],
        "notes": "Hero uses the pin-fin assembly GLB; outer envelope is identical across variants.",
    }
    return entries, meta


def shot_02_clear_lid_pinfin(
    args, preview: bool, samples: int
) -> tuple[list[dict], dict]:
    render_info, mats = _fresh_runtime()
    scene = bpy.context.scene
    rig = sb.build_studio(
        "dark_studio",
        camera_azimuth_deg=225.0,
        target=(0.0, 0.0, 0.025),
        catchlight=True,
    )
    # Rebalance toward rim and catchlight so the acrylic lid does not wash out
    # the coolant color with one large softbox reflection.
    rig.lights["key"].data.energy = 28.0
    rig.lights["rim_left"].data.energy = 36.0
    rig.lights["rim_right"].data.energy = 30.0
    rig.lights["fill"].data.energy = 9.0
    rig.lights["catchlight"].data.energy = 1.5
    coll = _props_collection(scene, "dark_studio")
    objs = _import_variant("pinfin")
    base, lid, oring, fluid = (
        objs["coldplate_base"],
        objs["coldplate_lid"],
        objs["oring_seal"],
        objs["fluid_domain"],
    )
    sb.assign_material(base, mats["al_7075_satin"])
    sb.assign_material(lid, mats["acrylic_clear_lid"])
    sb.assign_material(oring, mats["silicone_crimson"])
    fluid_mat = _set_fluid_gradient(mats, emission=0.45, density=65.0)
    sb.assign_material(fluid, fluid_mat)
    fluid.hide_render = False
    props = _add_props(coll, mats)
    framing = [base, lid, oring, fluid, props["inlet"], props["outlet"]] + props[
        "bolts"
    ]

    res = _scale_res((2400, 1800), preview, args.scale)
    cam, cinfo = sb.frame_camera(
        rig,
        framing,
        resolution=res,
        lens=50.0,
        azimuth_deg=225.0,
        elevation_deg=43.0,
        fill_height=0.76,
        max_width=0.90,
        fstop=8.0,
        focus_point=(0.0, -0.010, 0.011),
        name="Camera_clear_lid",
    )
    out_dir = Path(args.out_dir)
    png = out_dir / "02_clear_lid_pinfin.png"
    webp = None if (preview or args.no_webp) else out_dir / "02_clear_lid_pinfin.webp"
    entry = _render_entry(
        rig=rig,
        camera=cam,
        cam_info=cinfo,
        png_path=png,
        webp_path=webp,
        resolution=res,
        samples=samples,
        preset="dark_studio",
        shot_id="02",
        role="02_clear_lid_pinfin",
        title="Clear-lid pin-fin internal flow reveal",
        preview=preview,
    )
    meta = {
        "render": render_info,
        "preset": "dark_studio",
        "materials": {
            "coldplate_base": "al_7075_satin",
            "coldplate_lid": "acrylic_clear_lid",
            "oring_seal": "silicone_crimson",
            "fluid_domain": "fluid_sapphire_glass with teal to orange gradient",
            "fitting_inlet": "anodized_teal",
            "fitting_outlet": "anodized_signal_orange",
            "bolts": "steel_17_4ph_polished",
        },
    }
    return [entry], meta


def shot_03_three_variants_open(
    args, preview: bool, samples: int
) -> tuple[list[dict], dict]:
    render_info, mats = _fresh_runtime()
    scene = bpy.context.scene
    rig = sb.build_studio(
        "light_editorial",
        camera_azimuth_deg=252.0,
        target=(0.0, 0.0, 0.006),
        raking=True,
        catchlight=False,
    )
    bases = []
    spacing = 0.222  # 222 mm centers = 26 mm clear gap between 196 mm envelopes
    for variant, x_center in (
        ("serpentine", -spacing),
        ("parallel", 0.0),
        ("pinfin", spacing),
    ):
        objs = _import_variant(variant)
        base = objs["coldplate_base"]
        _delete_objects([o for k, o in objs.items() if k != "coldplate_base"])
        sb.assign_material(base, mats["al_7075_satin"])
        base.location = (x_center, 0.0, 0.0)
        bases.append(base)
    bpy.context.view_layer.update()

    res = _scale_res((2560, 1440), preview, args.scale)
    cam, cinfo = sb.frame_camera(
        rig,
        bases,
        resolution=res,
        lens=40.0,
        azimuth_deg=252.0,
        elevation_deg=48.0,
        fill_height=0.76,
        max_width=0.90,
        fstop=8.0,
        focus_point=(0.0, 0.0, 0.012),
        name="Camera_three_variants",
    )
    out_dir = Path(args.out_dir)
    png = out_dir / "03_three_variants_open.png"
    webp = (
        None if (preview or args.no_webp) else out_dir / "03_three_variants_open.webp"
    )
    entry = _render_entry(
        rig=rig,
        camera=cam,
        cam_info=cinfo,
        png_path=png,
        webp_path=webp,
        resolution=res,
        samples=samples,
        preset="light_editorial",
        shot_id="03",
        role="03_three_variants_open",
        title="Serpentine, Parallel, and Pin-Fin open baseplates side by side",
        preview=preview,
    )
    meta = {
        "render": render_info,
        "preset": "light_editorial",
        "layout": {
            "order_left_to_right": ["serpentine", "parallel", "pinfin"],
            "center_x_m": [-spacing, 0.0, spacing],
            "gap_mm": 26.0,
            "alignment": "same orientation, Y=0, Z=0",
        },
        "materials": {"coldplate_base": "al_7075_satin"},
    }
    return [entry], meta


def shot_04_exploded_pinfin(
    args, preview: bool, samples: int
) -> tuple[list[dict], dict]:
    render_info, mats = _fresh_runtime()
    scene = bpy.context.scene
    rig = sb.build_studio(
        "dark_studio",
        camera_azimuth_deg=240.0,
        target=(0.0, 0.0, 0.075),
        catchlight=True,
    )
    coll = _props_collection(scene, "dark_studio")
    objs = _import_variant("pinfin")
    base, lid, oring, fluid = (
        objs["coldplate_base"],
        objs["coldplate_lid"],
        objs["oring_seal"],
        objs["fluid_domain"],
    )
    sb.assign_material(base, mats["al_7075_satin"])
    sb.assign_material(lid, mats["anodized_dark_slate"])
    sb.assign_material(oring, mats["silicone_crimson"])
    fluid_mat = _set_fluid_gradient(mats, emission=0.08, density=58.0)
    sb.assign_material(fluid, fluid_mat)
    props = _add_props(coll, mats)

    # Staggered vertical explosion and horizontal fitting pull-out.
    fluid.location.z += 0.044
    oring.location.z += 0.082
    lid.location.z += 0.122
    for bolt in props["bolts"]:
        bolt.location.z += 0.152
    props["inlet"].location.x -= 0.050
    props["outlet"].location.x += 0.050
    bpy.context.view_layer.update()

    framing = [base, fluid, oring, lid, props["inlet"], props["outlet"]] + props[
        "bolts"
    ]
    res = _scale_res((2400, 1800), preview, args.scale)
    cam, cinfo = sb.frame_camera(
        rig,
        framing,
        resolution=res,
        lens=42.0,
        azimuth_deg=240.0,
        elevation_deg=27.0,
        fill_height=0.76,
        max_width=0.90,
        fstop=8.0,
        focus_point=(0.0, -0.010, 0.070),
        name="Camera_exploded",
    )
    out_dir = Path(args.out_dir)
    png = out_dir / "04_exploded_pinfin.png"
    webp = None if (preview or args.no_webp) else out_dir / "04_exploded_pinfin.webp"
    entry = _render_entry(
        rig=rig,
        camera=cam,
        cam_info=cinfo,
        png_path=png,
        webp_path=webp,
        resolution=res,
        samples=samples,
        preset="dark_studio",
        shot_id="04",
        role="04_exploded_pinfin",
        title="Pin-fin exploded assembly stack",
        preview=preview,
    )
    meta = {
        "render": render_info,
        "preset": "dark_studio",
        "explode_z_mm": {
            "fluid_domain": 44.0,
            "oring_seal": 82.0,
            "coldplate_lid": 122.0,
            "m4_bolts": 152.0,
        },
        "explode_x_mm": {"fitting_inlet": -34.0, "fitting_outlet": 34.0},
        "materials": {
            "coldplate_base": "al_7075_satin",
            "coldplate_lid": "anodized_dark_slate",
            "oring_seal": "silicone_crimson",
            "fluid_domain": "fluid_sapphire_glass with teal to orange gradient",
            "fitting_inlet": "anodized_teal",
            "fitting_outlet": "anodized_signal_orange",
            "bolts": "steel_17_4ph_polished",
        },
    }
    return [entry], meta


def _base_only_scene(variant: str, mats):
    objs = _import_variant(variant)
    base = objs["coldplate_base"]
    _delete_objects([o for k, o in objs.items() if k != "coldplate_base"])
    sb.assign_material(base, mats["al_7075_satin"])
    bpy.context.view_layer.update()
    return base


def shot_pinfin_macro(args, preview: bool, samples: int) -> tuple[list[dict], dict]:
    render_info, mats = _fresh_runtime()
    scene = bpy.context.scene
    rig = sb.build_studio(
        "dark_studio",
        camera_azimuth_deg=225.0,
        target=(-0.040, -0.004, 0.011),
        catchlight=True,
    )
    base = _base_only_scene("pinfin", mats)

    res = _scale_res((2400, 1800), preview, args.scale)
    # Framing region: inlet plenum and the inlet-side slice of the pin field.
    bbox = ((-0.064, -0.043, 0.001), (-0.008, 0.043, 0.0155))
    cam, cinfo = sb.frame_camera(
        rig,
        [base],
        bbox=bbox,
        resolution=res,
        lens=85.0,
        azimuth_deg=225.0,
        elevation_deg=31.0,
        fill_height=0.76,
        max_width=0.90,
        fstop=5.6,
        focus_point=(-0.054, -0.008, 0.0125),
        name="Camera_pinfin_macro",
    )
    out_dir = Path(args.out_dir) / "05_parts"
    png = out_dir / "part_pinfin_macro.png"
    webp = None if (preview or args.no_webp) else out_dir / "part_pinfin_macro.webp"
    entry = _render_entry(
        rig=rig,
        camera=cam,
        cam_info=cinfo,
        png_path=png,
        webp_path=webp,
        resolution=res,
        samples=samples,
        preset="dark_studio",
        shot_id="pinfin_macro",
        role="part_pinfin_macro",
        title="85 mm macro across the pin-fin array and inlet plenum",
        preview=preview,
    )
    meta = {
        "render": render_info,
        "preset": "dark_studio",
        "materials": {"coldplate_base": "al_7075_satin"},
        "framing_bbox_m": {"min": list(bbox[0]), "max": list(bbox[1])},
    }
    return [entry], meta


def _variant_base_shot(
    args, preview: bool, samples: int, variant: str, shot_name: str, title: str
) -> tuple[list[dict], dict]:
    render_info, mats = _fresh_runtime()
    scene = bpy.context.scene
    rig = sb.build_studio(
        "dark_studio",
        camera_azimuth_deg=225.0,
        target=(0.0, 0.0, 0.012),
        catchlight=True,
    )
    base = _base_only_scene(variant, mats)
    res = _scale_res((2400, 1800), preview, args.scale)
    cam, cinfo = sb.frame_camera(
        rig,
        [base],
        resolution=res,
        lens=85.0,
        azimuth_deg=225.0,
        elevation_deg=48.0,
        fill_height=0.76,
        max_width=0.90,
        fstop=8.0,
        focus_point=(0.0, 0.0, 0.012),
        name=f"Camera_{variant}_base",
    )
    out_dir = Path(args.out_dir) / "05_parts"
    png = out_dir / f"part_{variant}_base.png"
    webp = None if (preview or args.no_webp) else out_dir / f"part_{variant}_base.webp"
    entry = _render_entry(
        rig=rig,
        camera=cam,
        cam_info=cinfo,
        png_path=png,
        webp_path=webp,
        resolution=res,
        samples=samples,
        preset="dark_studio",
        shot_id=shot_name,
        role=f"part_{variant}_base",
        title=title,
        preview=preview,
    )
    meta = {
        "render": render_info,
        "preset": "dark_studio",
        "materials": {"coldplate_base": "al_7075_satin"},
    }
    return [entry], meta


def shot_serpentine_base(args, preview: bool, samples: int):
    return _variant_base_shot(
        args,
        preview,
        samples,
        "serpentine",
        "serpentine_base",
        "Isolated serpentine baseplate with continuous channel and seal groove",
    )


def shot_parallel_base(args, preview: bool, samples: int):
    return _variant_base_shot(
        args,
        preview,
        samples,
        "parallel",
        "parallel_base",
        "Isolated parallel micro-channel manifold baseplate",
    )


SHOT_FUNCS = {
    "01": shot_01_hero,
    "02": shot_02_clear_lid_pinfin,
    "03": shot_03_three_variants_open,
    "04": shot_04_exploded_pinfin,
    "pinfin_macro": shot_pinfin_macro,
    "serpentine_base": shot_serpentine_base,
    "parallel_base": shot_parallel_base,
}

SHOT_TITLES = {
    "01": "Hero 3/4 assembled",
    "02": "Clear-lid pin-fin internal flow reveal",
    "03": "Three-topology open comparison",
    "04": "Pin-fin exploded assembly",
    "pinfin_macro": "Pin-fin array and inlet plenum macro",
    "serpentine_base": "Serpentine baseplate",
    "parallel_base": "Parallel baseplate",
}


# ---------------------------------------------------------------------------
# CLI and manifest
# ---------------------------------------------------------------------------


def _parse_args(argv):
    parser = argparse.ArgumentParser(description="Render cold plate studio suite")
    parser.add_argument(
        "--shot", default="all", help="Shot id(s), comma separated, or all"
    )
    parser.add_argument(
        "--preview", action="store_true", help="Low resolution, low sample, no WebP"
    )
    parser.add_argument(
        "--scale", type=float, default=0.40, help="Preview resolution scale"
    )
    parser.add_argument(
        "--samples", type=int, default=None, help="Override Cycles samples"
    )
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT), help="Output directory")
    parser.add_argument("--no-webp", action="store_true", help="Skip WebP conversion")
    return parser.parse_args(argv)


def _expand_shots(text: str) -> list[str]:
    shots = []
    for part in text.split(","):
        token = part.strip().lower()
        if not token:
            continue
        mapped = SHOT_ALIASES.get(token)
        if mapped is None:
            raise SystemExit(f"Unknown shot token: {part}")
        if mapped == "all":
            return list(SHOT_ORDER)
        if mapped == "05":
            shots.extend(["pinfin_macro", "serpentine_base", "parallel_base"])
        elif mapped not in shots:
            shots.append(mapped)
    return shots


def _update_manifest(
    out_dir: Path, records: list[tuple[str, list[dict], dict]], preview: bool
):
    if preview:
        return
    manifest_path = out_dir / "manifest.json"
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text())
        except Exception:
            manifest = {}
    else:
        manifest = {}
    manifest.setdefault("project", "avionics-liquid-cold-plate")
    manifest.setdefault("suite", "cold_plate")
    manifest["generated_utc"] = datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )
    manifest["blender_version"] = bpy.app.version_string
    manifest["render_spec"] = {
        "engine": "CYCLES",
        "compute_device_type": "METAL",
        "samples": 256,
        "adaptive_threshold": 0.012,
        "denoiser": "OPENIMAGEDENOISE",
        "denoising_input_passes": "RGB_ALBEDO_NORMAL",
        "view_transform": "AgX",
        "look": "Medium High Contrast",
        "outputs": "PNG 8-bit lossless plus WebP quality 90",
    }
    entries = manifest.setdefault("shots", [])
    by_id = {entry.get("shot"): entry for entry in entries if isinstance(entry, dict)}
    for shot_id, shot_entries, meta in records:
        by_id[shot_id] = {
            "shot": shot_id,
            "title": SHOT_TITLES.get(shot_id, shot_id),
            "meta": meta,
            "renders": shot_entries,
        }
    manifest["shots"] = [by_id[key] for key in SHOT_ORDER if key in by_id]
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    args = _parse_args(argv)
    shots = _expand_shots(args.shot)
    out_dir = Path(args.out_dir)
    if args.preview:
        out_dir = out_dir / "_previews"
        samples = args.samples if args.samples is not None else 64
    else:
        samples = (
            args.samples if args.samples is not None else sb.RENDER_SPEC["samples"]
        )
    out_dir.mkdir(parents=True, exist_ok=True)
    args.out_dir = str(out_dir)

    started = time.time()
    records: list[tuple[str, list[dict], dict]] = []
    for shot_id in shots:
        func = SHOT_FUNCS[shot_id]
        print(
            f"=== Building shot {shot_id} preview={args.preview} samples={samples} ===",
            flush=True,
        )
        entries, meta = func(args, args.preview, samples)
        records.append((shot_id, entries, meta))
        _update_manifest(out_dir, records, args.preview)
    total = time.time() - started
    print(
        f"ALL_DONE shots={shots} preview={args.preview} total_s={total:.1f}", flush=True
    )
    summary_path = out_dir / (
        "preview_summary.json" if args.preview else "last_run.json"
    )
    summary_path.write_text(
        json.dumps(
            {
                "shots": [
                    {"shot": sid, "renders": entries} for sid, entries, _ in records
                ],
                "total_s": round(total, 2),
                "preview": args.preview,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
