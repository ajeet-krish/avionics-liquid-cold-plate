"""Reusable headless Blender studio rendering framework.

Designed for Apple Silicon Cycles Metal rendering and currently verified on
Blender 5.2.3 LTS with the Cycles addon enabled. The public helpers are kept
close to the Blender 4.x bpy API so the module ports back to 4.2+ with the
look-name fallback already included.

Main features:
- Cycles Metal GPU, 256 samples, adaptive 0.012, OIDN Albedo+Normal denoise
- AgX view transform with Medium High Contrast look
- dark_studio and light_editorial seamless cyclorama presets
- optional film_transparent RGBA cutout rendering
- reusable procedural PBR material library with micro-bevel shader normals
- camera-relative three-point plus dual-rim studio light rig
- perspective or orthographic auto-framing camera with bbox fit and DOF
- lossless PNG plus WebP quality 90 export helpers

Typical use from another script:
    import studio_base as sb
    sb.reset_scene()
    rig = sb.build_studio("dark_studio", camera_azimuth_deg=225.0)
    mats = sb.build_material_library()
    cam, cam_info = sb.frame_camera(rig, objects, resolution=(2400, 1800),
                                    lens=50.0, azimuth_deg=225.0, elevation_deg=40.0)
    sb.render_still(rig, cam, "renders/hero.png", (2400, 1800),
                    webp_path="renders/hero.webp")
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

import bpy
from mathutils import Matrix, Vector

MM = 0.001

RESOLUTION_SHAPES = {
    "hero_4x3": (2400, 1800),
    "card_1x1": (1920, 1920),
    "banner_16x9": (2560, 1440),
}

RENDER_SPEC = {
    "engine": "CYCLES",
    "device": "GPU",
    "compute_device_type": "METAL",
    "samples": 256,
    "adaptive_threshold": 0.012,
    "adaptive_min_samples": 32,
    "denoiser": "OPENIMAGEDENOISE",
    "denoising_input_passes": "RGB_ALBEDO_NORMAL",
    "view_transform": "AgX",
    "look": "Medium High Contrast",
    "look_fallbacks": (
        "AgX - Medium High Contrast",
        "AgX - Base Contrast",
        "None",
    ),
    "exposure": 0.0,
    "gamma": 1.0,
    "png_compression": 20,
    "webp_quality": 90,
}

STUDIO_PRESETS = {
    "dark_studio": {
        "floor_hex": "#12141a",
        "floor_roughness": 0.42,
        "floor_metallic": 0.0,
        "floor_specular": 0.38,
        "world_hex": "#08090c",
        "world_strength": 0.06,
        "key_power": 50.0,
        "key_size": (1.15, 0.85),
        "rim_left_power": 32.0,
        "rim_right_power": 27.0,
        "rim_size": (0.11, 0.95),
        "fill_power": 10.0,
        "fill_size": (0.95, 0.75),
        "catch_power": 1.5,
        "catch_size": 0.14,
        "raking_power": 0.0,
        "key_temp": 5600.0,
        "rim_temp": 6500.0,
        "fill_temp": 4200.0,
        "catch_temp": 5600.0,
        "raking_temp": 5000.0,
    },
    "light_editorial": {
        "floor_hex": "#eceef2",
        "floor_roughness": 0.58,
        "floor_metallic": 0.0,
        "floor_specular": 0.30,
        "world_hex": "#e9ebef",
        "world_strength": 0.10,
        "key_power": 10.0,
        "key_size": (1.35, 1.0),
        "rim_left_power": 4.0,
        "rim_right_power": 3.0,
        "rim_size": (0.14, 1.15),
        "fill_power": 2.0,
        "fill_size": (1.2, 0.95),
        "catch_power": 0.5,
        "catch_size": 0.16,
        "raking_power": 130.0,
        "key_temp": 5600.0,
        "rim_temp": 6500.0,
        "fill_temp": 4200.0,
        "catch_temp": 5600.0,
        "raking_temp": 5200.0,
    },
}

MATERIAL_KEYS = (
    "al_7075_satin",
    "ss_316l_machined",
    "steel_17_4ph_polished",
    "anodized_dark_slate",
    "anodized_cobalt",
    "anodized_signal_orange",
    "anodized_crimson",
    "anodized_teal",
    "brass_c360",
    "copper_winding",
    "carbon_2x2_twill",
    "silicone_charcoal",
    "silicone_crimson",
    "fluid_sapphire_glass",
    "acrylic_clear_lid",
)


# ---------------------------------------------------------------------------
# Color and math helpers
# ---------------------------------------------------------------------------


def srgb_to_linear_channel(value: float) -> float:
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgb(hex_color: str) -> tuple[float, float, float]:
    text = hex_color.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(ch * 2 for ch in text)
    rgb = tuple(int(text[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(srgb_to_linear_channel(c) for c in rgb)  # type: ignore[return-value]


def hex_to_linear_rgba(
    hex_color: str, alpha: float = 1.0
) -> tuple[float, float, float, float]:
    r, g, b = hex_to_linear_rgb(hex_color)
    return (r, g, b, alpha)


def kelvin_to_linear_rgb(kelvin: float) -> tuple[float, float, float]:
    """Approximate blackbody color, returned as normalized linear RGB."""
    temp = max(1000.0, min(40000.0, kelvin)) / 100.0
    if temp <= 66.0:
        red = 255.0
        green = 99.4708025861 * math.log(temp) - 161.1195681661
        if temp <= 19.0:
            blue = 0.0
        else:
            blue = 138.5177312231 * math.log(temp - 10.0) - 305.0447927307
    else:
        red = 329.698727446 * ((temp - 60.0) ** -0.1332047592)
        green = 288.1221695283 * ((temp - 60.0) ** -0.0755148492)
        blue = 255.0
    srgb = [max(0.0, min(255.0, c)) / 255.0 for c in (red, green, blue)]
    lin = [srgb_to_linear_channel(c) for c in srgb]
    peak = max(lin) or 1.0
    return (lin[0] / peak, lin[1] / peak, lin[2] / peak)


def rotate_xy(x: float, y: float, angle_rad: float) -> tuple[float, float]:
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    return (x * ca - y * sa, x * sa + y * ca)


def look_at_quaternion(position: Vector, target: Vector) -> "Quaternion":
    direction = target - position
    if direction.length < 1e-9:
        return Matrix.Identity(4).to_quaternion()
    return direction.to_track_quat("-Z", "Y")


# ---------------------------------------------------------------------------
# Scene, render and hardware settings
# ---------------------------------------------------------------------------


def reset_scene() -> None:
    """Start a clean empty file while keeping the current preferences."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"


def _enable_cycles_addon() -> None:
    try:
        import addon_utils

        addon_utils.enable("cycles", default_set=False, persistent=True)
    except Exception:
        pass


def configure_render(
    scene: bpy.types.Scene | None = None,
    *,
    samples: int | None = None,
    adaptive_threshold: float | None = None,
    transparent: bool = False,
    device: str | None = None,
) -> dict:
    """Configure Cycles Metal GPU, AgX and denoise settings on a scene."""
    scene = scene or bpy.context.scene
    _enable_cycles_addon()

    scene.render.engine = "CYCLES"
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.use_file_extension = True
    scene.render.use_persistent_data = True

    try:
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
        scene.render.image_settings.color_depth = "8"
        scene.render.image_settings.compression = RENDER_SPEC["png_compression"]
    except Exception:
        pass

    prefs = bpy.context.preferences.addons["cycles"].preferences
    wanted_device = device or RENDER_SPEC["device"]
    if wanted_device == "GPU":
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        metal_found = False
        for dev in prefs.devices:
            enabled = dev.type == "METAL"
            dev.use = enabled
            metal_found = metal_found or enabled
        if not metal_found:
            raise RuntimeError("No Metal GPU compute device found for Cycles")
        scene.cycles.device = "GPU"
    else:
        scene.cycles.device = "CPU"

    cy = scene.cycles
    cy.samples = int(samples if samples is not None else RENDER_SPEC["samples"])
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = float(
        adaptive_threshold
        if adaptive_threshold is not None
        else RENDER_SPEC["adaptive_threshold"]
    )
    cy.adaptive_min_samples = int(RENDER_SPEC["adaptive_min_samples"])
    cy.use_denoising = True
    cy.denoiser = RENDER_SPEC["denoiser"]
    cy.denoising_input_passes = RENDER_SPEC["denoising_input_passes"]
    for attr, val in (
        ("denoising_prefilter", "ACCURATE"),
        ("use_light_tree", True),
        ("max_bounces", 16),
        ("diffuse_bounces", 4),
        ("glossy_bounces", 8),
        ("transmission_bounces", 16),
        ("volume_bounces", 4),
        ("transparent_max_bounces", 16),
        ("sample_clamp_direct", 0.0),
        ("sample_clamp_indirect", 10.0),
        ("blur_glossy", 1.0),
        ("caustics_reflective", False),
        ("caustics_refractive", False),
    ):
        if hasattr(cy, attr):
            try:
                setattr(cy, attr, val)
            except Exception:
                pass
    try:
        cy.filter_width = 1.5
    except Exception:
        pass

    vs = scene.view_settings
    vs.view_transform = RENDER_SPEC["view_transform"]
    look_set = False
    for look in (RENDER_SPEC["look"],) + tuple(RENDER_SPEC["look_fallbacks"]):
        try:
            vs.look = look
            look_set = True
            break
        except Exception:
            continue
    if not look_set:
        try:
            vs.look = "None"
        except Exception:
            pass
    vs.exposure = float(RENDER_SPEC["exposure"])
    vs.gamma = float(RENDER_SPEC["gamma"])
    try:
        scene.display_settings.display_device = "sRGB"
    except Exception:
        pass

    return {
        "engine": scene.render.engine,
        "device": scene.cycles.device,
        "compute_device_type": prefs.compute_device_type
        if hasattr(prefs, "compute_device_type")
        else None,
        "samples": scene.cycles.samples,
        "adaptive_threshold": scene.cycles.adaptive_threshold,
        "denoiser": scene.cycles.denoiser,
        "denoising_input_passes": scene.cycles.denoising_input_passes,
        "view_transform": vs.view_transform,
        "look": vs.look,
    }


# ---------------------------------------------------------------------------
# Material library
# ---------------------------------------------------------------------------


def _new_material(name: str):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
    else:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
    nt = mat.node_tree
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (700, 40)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 40)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def _node(nt: bpy.types.NodeTree, kind: str, label: str | None = None, loc=(0, 0)):
    node = nt.nodes.new(kind)
    if label:
        node.label = label
        node.name = label
    node.location = loc
    return node


def _object_coords(
    nt, *, scale=(1.0, 1.0, 1.0), rotation=(0.0, 0.0, 0.0), location=(-900, 0)
):
    tc = _node(nt, "ShaderNodeTexCoord", "ObjectCoords", location)
    mapping = _node(
        nt, "ShaderNodeMapping", "CoordMapping", (location[0] + 190, location[1])
    )
    mapping.vector_type = "POINT"
    mapping.inputs["Scale"].default_value = scale
    mapping.inputs["Rotation"].default_value = rotation
    mapping.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    nt.links.new(tc.outputs["Object"], mapping.inputs["Vector"])
    return mapping.outputs["Vector"]


def _wire_surface(
    nt,
    bsdf,
    *,
    base_hex: str,
    metallic: float,
    roughness: float,
    ior: float = 1.5,
    bevel_mm: float = 0.22,
    grain_scale: float = 3200.0,
    grain_bump: float = 0.06,
    grain_dist_mm: float = 0.12,
    grain_strength: float = 0.50,
    roughness_var: float = 0.0,
    noise_detail: float = 2.0,
    mapping_scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    mapping_rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
    anisotropic: float = 0.0,
    radial_tangent: bool = False,
    specular_level: float = 0.5,
    coat_weight: float = 0.0,
    coat_roughness: float = 0.03,
    sheen_weight: float = 0.0,
    emission_hex: str | None = None,
    emission_strength: float = 0.0,
):
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(base_hex)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = ior
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular_level
    if coat_weight > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat_weight
        bsdf.inputs["Coat Roughness"].default_value = coat_roughness
    if sheen_weight > 0.0 and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen_weight
    if emission_hex is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = hex_to_linear_rgba(emission_hex)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if anisotropic > 0.0 and "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = anisotropic
        if "Anisotropic Rotation" in bsdf.inputs:
            bsdf.inputs["Anisotropic Rotation"].default_value = 0.25
        if radial_tangent:
            tangent = _node(nt, "ShaderNodeTangent", "RadialTangent", (20, -240))
            tangent.direction_type = "RADIAL"
            tangent.axis = "Z"
            nt.links.new(tangent.outputs["Tangent"], bsdf.inputs["Tangent"])

    coord = None
    noise = None
    if grain_scale > 0.0 or roughness_var > 0.0:
        coord = _object_coords(nt, scale=mapping_scale, rotation=mapping_rotation)
        noise = _node(nt, "ShaderNodeTexNoise", "MicroGrain", (-560, -40))
        noise.noise_dimensions = "3D"
        noise.inputs["Scale"].default_value = grain_scale
        noise.inputs["Detail"].default_value = noise_detail
        noise.inputs["Roughness"].default_value = grain_strength
        noise.inputs["Lacunarity"].default_value = 2.0
        noise.inputs["Distortion"].default_value = 0.0
        nt.links.new(coord, noise.inputs["Vector"])

    if noise is not None and roughness_var > 0.0:
        rmap = _node(nt, "ShaderNodeMapRange", "RoughnessRange", (-160, -120))
        rmap.clamp = True
        rmap.inputs["From Min"].default_value = 0.28
        rmap.inputs["From Max"].default_value = 0.72
        rmap.inputs["To Min"].default_value = max(0.0, roughness - roughness_var)
        rmap.inputs["To Max"].default_value = min(1.0, roughness + roughness_var)
        nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
        nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    normal_out = None
    if grain_bump > 0.0 and noise is not None:
        bump = _node(nt, "ShaderNodeBump", "MicroBump", (-120, 180))
        bump.inputs["Strength"].default_value = grain_bump
        bump.inputs["Distance"].default_value = grain_dist_mm * MM
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        normal_out = bump.outputs["Normal"]

    if bevel_mm > 0.0:
        bevel = _node(nt, "ShaderNodeBevel", "MicroBevel", (-380, 320))
        if "Radius" in bevel.inputs:
            bevel.inputs["Radius"].default_value = bevel_mm * MM
        try:
            bevel.samples = 4
        except Exception:
            pass
        if normal_out is not None and noise is not None:
            bump_node = nt.nodes.get("MicroBump")
            nt.links.new(bevel.outputs["Normal"], bump_node.inputs["Normal"])
        else:
            normal_out = bevel.outputs["Normal"]
    if normal_out is not None:
        nt.links.new(normal_out, bsdf.inputs["Normal"])


def _build_carbon_material(name: str = "carbon_2x2_twill"):
    mat, nt, bsdf, _out = _new_material(name)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = 1.55
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.08
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.45

    pitch = 4.6 * MM
    coord = _object_coords(
        nt, rotation=(0.0, 0.0, math.radians(45.0)), location=(-1500, 0)
    )

    sep = _node(nt, "ShaderNodeSeparateXYZ", "WeaveAxes", (-1260, 60))
    nt.links.new(coord, sep.inputs["Vector"])

    def math_node(op: str, label: str, loc, a=None, b=None):
        node = _node(nt, "ShaderNodeMath", label, loc)
        node.operation = op
        if a is not None:
            if hasattr(a, "node"):
                nt.links.new(a, node.inputs[0])
            else:
                node.inputs[0].default_value = a
        if b is not None:
            if hasattr(b, "node"):
                nt.links.new(b, node.inputs[1])
            else:
                node.inputs[1].default_value = b
        return node

    inv_pitch = 1.0 / pitch
    u = math_node("MULTIPLY", "WeaveU", (-1060, 140), sep.outputs["X"], inv_pitch)
    v = math_node("MULTIPLY", "WeaveV", (-1060, -20), sep.outputs["Y"], inv_pitch)

    def fract_of(src, label, y):
        fl = math_node("FLOOR", label + "Floor", (-860, y), src.outputs[0])
        sub = math_node(
            "SUBTRACT", label + "Frac", (-680, y), src.outputs[0], fl.outputs[0]
        )
        return fl.outputs[0], sub.outputs[0]

    fu, frac_u = fract_of(u, "U", 160)
    fv, frac_v = fract_of(v, "V", -20)
    # Need node objects for further wiring.
    u_frac_node = nt.nodes["UFrac"]
    v_frac_node = nt.nodes["VFrac"]

    int_sum = math_node("ADD", "CellSum", (-500, 60), fu, fv)
    mod4 = math_node("MODULO", "TwillMod4", (-320, 60), int_sum.outputs[0], 4.0)
    warp_wins = math_node("LESS_THAN", "WarpWins", (-140, 60), mod4.outputs[0], 2.0)

    def sin_pi(src, label, y):
        mul = math_node("MULTIPLY", label + "Pi", (-500, y), src.outputs[0], math.pi)
        sin_node = math_node("SINE", label, (-320, y), mul.outputs[0])
        return sin_node.outputs[0]

    su = sin_pi(u_frac_node, "SinU", 320)
    sv = sin_pi(v_frac_node, "SinV", 480)

    # Warp runs along Y, its cross profile is sin(pi * frac_u).
    # Weft runs along X, its cross profile is sin(pi * frac_v).
    warp_h = math_node("MULTIPLY", "WarpHeight", (-120, 320), su, 0.75)
    weft_h = math_node("MULTIPLY", "WeftHeight", (-120, 480), sv, 0.75)
    height_mix = math_node(
        "ADD", "WeaveHeight", (60, 380), warp_h.outputs[0], weft_h.outputs[0]
    )
    # Add tow over/under bias selected by warp_wins.
    bias_mul = math_node(
        "MULTIPLY", "WeaveBiasMul", (240, 380), warp_wins.outputs[0], 2.0
    )
    bias_sub = math_node("SUBTRACT", "WeaveBias", (420, 380), bias_mul.outputs[0], 1.0)
    bias_scale = math_node(
        "MULTIPLY", "WeaveBiasScale", (600, 380), bias_sub.outputs[0], 0.35
    )
    height_total = math_node(
        "ADD",
        "WeaveHeightTotal",
        (760, 380),
        height_mix.outputs[0],
        bias_scale.outputs[0],
    )

    # Subtle carbon color and roughness variation between warp and weft.
    dark = hex_to_linear_rgba("#15181d")
    light = hex_to_linear_rgba("#22262d")
    col_mix = _node(nt, "ShaderNodeMixRGB", "WeaveColor", (-120, 200))
    col_mix.blend_type = "MIX"
    nt.links.new(warp_wins.outputs[0], col_mix.inputs["Fac"])
    col_mix.inputs["Color1"].default_value = light
    col_mix.inputs["Color2"].default_value = dark
    nt.links.new(col_mix.outputs["Color"], bsdf.inputs["Base Color"])

    rough_mix = _node(nt, "ShaderNodeMapRange", "WeaveRoughness", (-120, 20))
    rough_mix.clamp = True
    nt.links.new(warp_wins.outputs[0], rough_mix.inputs["Value"])
    rough_mix.inputs["From Min"].default_value = 0.0
    rough_mix.inputs["From Max"].default_value = 1.0
    rough_mix.inputs["To Min"].default_value = 0.38
    rough_mix.inputs["To Max"].default_value = 0.22
    nt.links.new(rough_mix.outputs["Result"], bsdf.inputs["Roughness"])

    grain_coord = _object_coords(nt, location=(-1500, -520))
    grain = _node(nt, "ShaderNodeTexNoise", "MicroGrain", (-1200, -520))
    grain.inputs["Scale"].default_value = 4200.0
    grain.inputs["Detail"].default_value = 2.0
    grain.inputs["Roughness"].default_value = 0.5
    nt.links.new(grain_coord, grain.inputs["Vector"])

    height_with_grain = math_node(
        "ADD",
        "WeaveHeightGrain",
        (920, 380),
        height_total.outputs[0],
        grain.outputs["Fac"],
    )
    bump = _node(nt, "ShaderNodeBump", "WeaveBump", (640, 140))
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.12 * MM
    nt.links.new(height_with_grain.outputs[0], bump.inputs["Height"])
    bevel = _node(nt, "ShaderNodeBevel", "MicroBevel", (360, 420))
    if "Radius" in bevel.inputs:
        bevel.inputs["Radius"].default_value = 0.20 * MM
    try:
        bevel.samples = 4
    except Exception:
        pass
    nt.links.new(bevel.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _build_fluid_material(
    name: str = "fluid_sapphire_glass",
    *,
    gradient_hex: tuple[str, str] | None = None,
    x_min: float = -0.098,
    x_max: float = 0.098,
    emission_strength: float = 0.0,
    density: float = 13.0,
):
    mat, nt, bsdf, out = _new_material(name)
    base_hex = "#1ca3ec"
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(base_hex)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Transmission Weight"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.5

    vol = _node(nt, "ShaderNodeVolumeAbsorption", "FluidAbsorption", (260, -220))
    vol.inputs["Color"].default_value = hex_to_linear_rgba(base_hex)
    vol.inputs["Density"].default_value = density
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])

    if gradient_hex is not None:
        inlet_hex, outlet_hex = gradient_hex
        tc = _node(nt, "ShaderNodeTexCoord", "FLUID_GRAD_Coords", (-900, -260))
        sep = _node(nt, "ShaderNodeSeparateXYZ", "FLUID_GRAD_Sep", (-700, -260))
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        mr = _node(nt, "ShaderNodeMapRange", "FLUID_GRAD_Range", (-500, -260))
        mr.clamp = True
        mr.inputs["From Min"].default_value = x_min
        mr.inputs["From Max"].default_value = x_max
        mr.inputs["To Min"].default_value = 0.0
        mr.inputs["To Max"].default_value = 1.0
        nt.links.new(sep.outputs["X"], mr.inputs["Value"])
        ramp = _node(nt, "ShaderNodeValToRGB", "FLUID_GRAD_Ramp", (-280, -260))
        ramp.color_ramp.interpolation = "EASE"
        e0 = ramp.color_ramp.elements[0]
        e0.position = 0.0
        e0.color = hex_to_linear_rgba(inlet_hex)
        e1 = ramp.color_ramp.elements[1]
        e1.position = 1.0
        e1.color = hex_to_linear_rgba(outlet_hex)
        emid = ramp.color_ramp.elements.new(0.50)
        emid.color = hex_to_linear_rgba(base_hex)
        nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], vol.inputs["Color"])
        # Keep sapphire as the dominant glass tint, with a subtle thermal shift
        # toward teal at the inlet and signal orange at the outlet.
        mix = _node(nt, "ShaderNodeMixRGB", "FLUID_GRAD_Tint", (-60, -420))
        mix.blend_type = "MIX"
        mix.inputs["Fac"].default_value = 0.44
        mix.inputs["Color1"].default_value = hex_to_linear_rgba(base_hex)
        nt.links.new(ramp.outputs["Color"], mix.inputs["Color2"])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        if emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
            nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def build_material_library() -> dict[str, bpy.types.Material]:
    """Create all shared procedural PBR materials keyed by material id."""
    mats: dict[str, bpy.types.Material] = {}

    specs = [
        (
            "al_7075_satin",
            dict(
                base_hex="#cfd4dc",
                metallic=0.95,
                roughness=0.26,
                roughness_var=0.03,
                bevel_mm=0.25,
                grain_scale=5200.0,
                grain_bump=0.065,
                grain_dist_mm=0.12,
            ),
        ),
        (
            "ss_316l_machined",
            dict(
                base_hex="#c4c9cf",
                metallic=0.98,
                roughness=0.20,
                roughness_var=0.025,
                bevel_mm=0.22,
                grain_scale=2400.0,
                grain_bump=0.045,
                grain_dist_mm=0.10,
                mapping_scale=(1.0, 1.0, 0.08),
                anisotropic=0.50,
                radial_tangent=True,
            ),
        ),
        (
            "steel_17_4ph_polished",
            dict(
                base_hex="#e2e6ec",
                metallic=1.0,
                roughness=0.10,
                roughness_var=0.012,
                bevel_mm=0.18,
                grain_scale=3200.0,
                grain_bump=0.025,
                grain_dist_mm=0.07,
            ),
        ),
        (
            "anodized_dark_slate",
            dict(
                base_hex="#262a33",
                metallic=0.88,
                roughness=0.34,
                roughness_var=0.03,
                bevel_mm=0.28,
                grain_scale=3600.0,
                grain_bump=0.06,
                grain_dist_mm=0.14,
            ),
        ),
        (
            "anodized_cobalt",
            dict(
                base_hex="#1d63dc",
                metallic=0.88,
                roughness=0.28,
                roughness_var=0.025,
                bevel_mm=0.24,
                grain_scale=4000.0,
                grain_bump=0.05,
                grain_dist_mm=0.12,
            ),
        ),
        (
            "anodized_signal_orange",
            dict(
                base_hex="#e85a1c",
                metallic=0.85,
                roughness=0.26,
                roughness_var=0.025,
                bevel_mm=0.24,
                grain_scale=4000.0,
                grain_bump=0.05,
                grain_dist_mm=0.12,
            ),
        ),
        (
            "anodized_crimson",
            dict(
                base_hex="#c82333",
                metallic=0.88,
                roughness=0.26,
                roughness_var=0.025,
                bevel_mm=0.24,
                grain_scale=4200.0,
                grain_bump=0.05,
                grain_dist_mm=0.12,
            ),
        ),
        (
            "anodized_teal",
            dict(
                base_hex="#0fa3b1",
                metallic=0.88,
                roughness=0.28,
                roughness_var=0.025,
                bevel_mm=0.24,
                grain_scale=4200.0,
                grain_bump=0.05,
                grain_dist_mm=0.12,
            ),
        ),
        (
            "brass_c360",
            dict(
                base_hex="#d4a23a",
                metallic=0.98,
                roughness=0.22,
                roughness_var=0.03,
                bevel_mm=0.22,
                grain_scale=3000.0,
                grain_bump=0.045,
                grain_dist_mm=0.10,
                anisotropic=0.22,
                radial_tangent=True,
            ),
        ),
        (
            "copper_winding",
            dict(
                base_hex="#b85d2e",
                metallic=0.98,
                roughness=0.20,
                roughness_var=0.035,
                bevel_mm=0.22,
                grain_scale=2600.0,
                grain_bump=0.05,
                grain_dist_mm=0.10,
                anisotropic=0.30,
                radial_tangent=True,
            ),
        ),
        (
            "silicone_charcoal",
            dict(
                base_hex="#1e2128",
                metallic=0.0,
                roughness=0.78,
                roughness_var=0.03,
                bevel_mm=0.30,
                grain_scale=2100.0,
                grain_bump=0.22,
                grain_dist_mm=0.22,
                specular_level=0.35,
                sheen_weight=0.08,
            ),
        ),
        (
            "silicone_crimson",
            dict(
                base_hex="#c82333",
                metallic=0.0,
                roughness=0.62,
                roughness_var=0.03,
                bevel_mm=0.30,
                grain_scale=2100.0,
                grain_bump=0.20,
                grain_dist_mm=0.22,
                specular_level=0.38,
                sheen_weight=0.10,
            ),
        ),
    ]
    for key, kwargs in specs:
        mat, nt, bsdf, _out = _new_material(key)
        _wire_surface(nt, bsdf, **kwargs)
        mats[key] = mat

    mats["carbon_2x2_twill"] = _build_carbon_material("carbon_2x2_twill")
    mats["fluid_sapphire_glass"] = _build_fluid_material("fluid_sapphire_glass")

    # Acrylic clear lid: crystal clear dielectric with micro-bevel only.
    mat, nt, bsdf, _out = _new_material("acrylic_clear_lid")
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba("#f5f8fc")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.03
    bsdf.inputs["IOR"].default_value = 1.49
    bsdf.inputs["Transmission Weight"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.5
    bevel = _node(nt, "ShaderNodeBevel", "MicroBevel", (-380, 320))
    if "Radius" in bevel.inputs:
        bevel.inputs["Radius"].default_value = 0.20 * MM
    try:
        bevel.samples = 4
    except Exception:
        pass
    nt.links.new(bevel.outputs["Normal"], bsdf.inputs["Normal"])
    mats["acrylic_clear_lid"] = mat

    return mats


def fluid_with_gradient(
    base_material: bpy.types.Material,
    inlet_hex: str = "#0fa3b1",
    outlet_hex: str = "#e85a1c",
    *,
    x_min: float = -0.098,
    x_max: float = 0.098,
    emission_strength: float = 0.10,
    density: float = 13.0,
) -> bpy.types.Material:
    """Return a rebuilt fluid material with an X-axis thermal color gradient."""
    return _build_fluid_material(
        base_material.name,
        gradient_hex=(inlet_hex, outlet_hex),
        x_min=x_min,
        x_max=x_max,
        emission_strength=emission_strength,
        density=density,
    )


def assign_material(obj: bpy.types.Object, material: bpy.types.Material) -> None:
    if obj.type != "MESH":
        return
    obj.data.materials.clear()
    obj.data.materials.append(material)
    for poly in obj.data.polygons:
        poly.material_index = 0


# ---------------------------------------------------------------------------
# GLB import helpers
# ---------------------------------------------------------------------------


def import_glb(
    path: str | os.PathLike, *, flatten: bool = True, collection=None
) -> dict[str, bpy.types.Object]:
    """Import a GLB and return body objects keyed by their base node name.

    With flatten=True, each mesh object receives its world transform baked into
    mesh data and is parented to no object, so local coordinates are meters in
    Z-up world space and object transforms can be used directly for staging.
    """
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    new_objects = [obj for obj in bpy.data.objects if obj not in before]
    meshes = [obj for obj in new_objects if obj.type == "MESH"]
    empties = [obj for obj in new_objects if obj.type == "EMPTY"]

    if flatten:
        for obj in meshes:
            world = obj.matrix_world.copy()
            obj.data.transform(world)
            obj.data.update()
            obj.parent = None
            obj.matrix_world = Matrix.Identity(4)
        for obj in empties:
            bpy.data.objects.remove(obj, do_unlink=True)
    else:
        for obj in meshes:
            obj.parent = None
            obj.matrix_world = obj.matrix_world.copy()

    bpy.context.view_layer.update()
    if collection is not None:
        for obj in meshes:
            for coll in list(obj.users_collection):
                coll.objects.unlink(obj)
            collection.objects.link(obj)

    result: dict[str, bpy.types.Object] = {}
    for obj in meshes:
        key = obj.name.split(".")[0]
        result[key] = obj
    return result


# ---------------------------------------------------------------------------
# Studio presets: cyclorama, world, and camera-relative light rig
# ---------------------------------------------------------------------------


@dataclass
class StudioRig:
    preset: str
    collection: bpy.types.Collection
    cyc: bpy.types.Object
    world: bpy.types.World
    lights: dict[str, bpy.types.Object]
    target: Vector
    camera_azimuth_deg: float
    camera_basis: dict[str, Vector] = field(default_factory=dict)


def _new_collection(name: str, scene: bpy.types.Scene) -> bpy.types.Collection:
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        scene.collection.children.link(coll)
    return coll


def _make_cyclorama_mesh(
    name: str,
    *,
    floor_radius: float = 2.2,
    cove_radius: float = 1.0,
    wall_top: float = 3.2,
    segments: int = 128,
    arc_steps: int = 20,
) -> bpy.types.Object:
    profile: list[tuple[float, float]] = []
    for frac in (0.0, 0.08, 0.18, 0.30, 0.45, 0.62, 0.80, 1.0):
        profile.append((floor_radius * frac, 0.0))
    for step in range(1, arc_steps + 1):
        theta = (math.pi / 2.0) * (step / arc_steps)
        r = floor_radius + cove_radius * math.sin(theta)
        z = cove_radius * (1.0 - math.cos(theta))
        profile.append((r, z))
    wall_r = floor_radius + cove_radius
    wall_bottom = cove_radius
    for frac in (0.25, 0.55, 0.85, 1.0):
        profile.append((wall_r, wall_bottom + (wall_top - wall_bottom) * frac))

    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []
    rings: list[list[int]] = []
    # Center vertex, then rings starting from profile[1:].
    verts.append((0.0, 0.0, 0.0))
    center = 0
    for r, z in profile[1:]:
        ring = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            ring.append(len(verts))
            verts.append((r * math.cos(ang), r * math.sin(ang), z))
        rings.append(ring)

    first_ring = rings[0]
    for s in range(segments):
        s2 = (s + 1) % segments
        faces.append((center, first_ring[s], first_ring[s2]))
    for r_i in range(len(rings) - 1):
        ra, rb = rings[r_i], rings[r_i + 1]
        for s in range(segments):
            s2 = (s + 1) % segments
            faces.append((ra[s], rb[s], rb[s2], ra[s2]))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    return obj


def _make_floor_material(
    name: str, hex_color: str, roughness: float, metallic: float, specular: float
):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
    else:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
    nt = mat.node_tree
    out = _node(nt, "ShaderNodeOutputMaterial", "Output", (420, 0))
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled", "FloorBSDF", (100, 0))
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = 1.5
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular

    # Barely-there surface variation so the floor never reads as flat digital fill.
    tc = _node(nt, "ShaderNodeTexCoord", "FloorCoords", (-720, -120))
    noise = _node(nt, "ShaderNodeTexNoise", "FloorNoise", (-500, -120))
    noise.inputs["Scale"].default_value = 36.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    rmap = _node(nt, "ShaderNodeMapRange", "FloorRoughRange", (-260, -120))
    rmap.clamp = True
    rmap.inputs["From Min"].default_value = 0.30
    rmap.inputs["From Max"].default_value = 0.70
    rmap.inputs["To Min"].default_value = max(0.0, roughness - 0.025)
    rmap.inputs["To Max"].default_value = min(1.0, roughness + 0.025)
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    bump = _node(nt, "ShaderNodeBump", "FloorBump", (-60, 160))
    bump.inputs["Strength"].default_value = 0.015
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_world(name: str, hex_color: str, strength: float) -> bpy.types.World:
    world = bpy.data.worlds.get(name)
    if world is None:
        world = bpy.data.worlds.new(name)
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = hex_to_linear_rgba(hex_color)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def _add_area_light(
    name: str,
    *,
    location: Vector,
    target: Vector,
    kelvin: float,
    power: float,
    size_x: float,
    size_y: float,
    collection: bpy.types.Collection,
) -> bpy.types.Object:
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size = size_x
    data.size_y = size_y
    data.energy = power
    data.color = kelvin_to_linear_rgb(kelvin)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = look_at_quaternion(location, target).to_euler()
    return obj


def build_studio(
    preset: str = "dark_studio",
    *,
    scene: bpy.types.Scene | None = None,
    camera_azimuth_deg: float = 225.0,
    target: Sequence[float] = (0.0, 0.0, 0.02),
    catchlight: bool = False,
    raking: bool = False,
    rig_scale: float = 1.0,
) -> StudioRig:
    """Build cyclorama, world, and camera-relative 3-point plus dual-rim rig."""
    if preset not in STUDIO_PRESETS:
        raise ValueError(f"Unknown studio preset: {preset}")
    scene = scene or bpy.context.scene
    cfg = STUDIO_PRESETS[preset]
    coll = _new_collection(f"Studio_{preset}", scene)
    target_v = Vector(target)

    floor_mat = _make_floor_material(
        f"studio_{preset}_cyc",
        cfg["floor_hex"],
        cfg["floor_roughness"],
        cfg["floor_metallic"],
        cfg["floor_specular"],
    )
    cyc = _make_cyclorama_mesh(f"Cyclorama_{preset}")
    cyc.data.materials.append(floor_mat)
    coll.objects.link(cyc)

    world = _make_world(f"World_{preset}", cfg["world_hex"], cfg["world_strength"])
    scene.world = world

    # Camera basis: u points from target toward camera, r points camera-right.
    az = math.radians(camera_azimuth_deg)
    u = Vector((math.cos(az), math.sin(az), 0.0))
    r = Vector((-math.sin(az), math.cos(az), 0.0))
    up = Vector((0.0, 0.0, 1.0))
    s = float(rig_scale)

    def stage_point(right_offset: float, toward_cam: float, height: float) -> Vector:
        return (
            target_v + r * (right_offset * s) + u * (toward_cam * s) + up * (height * s)
        )

    aim = target_v + up * 0.015
    lights: dict[str, bpy.types.Object] = {}

    key_loc = stage_point(-0.52, 0.58, 1.02)
    lights["key"] = _add_area_light(
        "Key_Softbox",
        location=key_loc,
        target=aim,
        kelvin=cfg["key_temp"],
        power=cfg["key_power"],
        size_x=cfg["key_size"][0],
        size_y=cfg["key_size"][1],
        collection=coll,
    )

    rim_l_loc = stage_point(-0.64, -0.72, 0.36)
    lights["rim_left"] = _add_area_light(
        "Rim_Cool_Left",
        location=rim_l_loc,
        target=aim + up * 0.01,
        kelvin=cfg["rim_temp"],
        power=cfg["rim_left_power"],
        size_x=cfg["rim_size"][0],
        size_y=cfg["rim_size"][1],
        collection=coll,
    )

    rim_r_loc = stage_point(0.70, -0.58, 0.44)
    lights["rim_right"] = _add_area_light(
        "Rim_Cool_Right",
        location=rim_r_loc,
        target=aim + up * 0.01,
        kelvin=cfg["rim_temp"],
        power=cfg["rim_right_power"],
        size_x=cfg["rim_size"][0],
        size_y=cfg["rim_size"][1],
        collection=coll,
    )

    fill_loc = stage_point(0.72, 0.46, 0.38)
    lights["fill"] = _add_area_light(
        "Fill_Warm",
        location=fill_loc,
        target=aim,
        kelvin=cfg["fill_temp"],
        power=cfg["fill_power"],
        size_x=cfg["fill_size"][0],
        size_y=cfg["fill_size"][1],
        collection=coll,
    )

    if catchlight:
        catch_loc = stage_point(0.30, 0.88, 0.11)
        lights["catchlight"] = _add_area_light(
            "Macro_Catchlight",
            location=catch_loc,
            target=aim,
            kelvin=cfg["catch_temp"],
            power=cfg["catch_power"],
            size_x=cfg["catch_size"],
            size_y=cfg["catch_size"],
            collection=coll,
        )

    if raking and cfg["raking_power"] > 0.0:
        rake_loc = stage_point(-0.65, 0.72, 0.13)
        lights["raking"] = _add_area_light(
            "Raking_Side_Strip",
            location=rake_loc,
            target=aim,
            kelvin=cfg["raking_temp"],
            power=cfg["raking_power"],
            size_x=0.05,
            size_y=0.36,
            collection=coll,
        )
        rake2_loc = stage_point(1.15, 0.38, 0.38)
        lights["raking_kicker"] = _add_area_light(
            "Raking_Kicker",
            location=rake2_loc,
            target=aim,
            kelvin=cfg["rim_temp"],
            power=cfg["raking_power"] * 0.12,
            size_x=0.10,
            size_y=0.65,
            collection=coll,
        )

    return StudioRig(
        preset=preset,
        collection=coll,
        cyc=cyc,
        world=world,
        lights=lights,
        target=target_v,
        camera_azimuth_deg=camera_azimuth_deg,
        camera_basis={"u": u, "r": r, "up": up},
    )


# ---------------------------------------------------------------------------
# Camera framing and DOF
# ---------------------------------------------------------------------------


def world_bbox(objects: Iterable[bpy.types.Object]) -> tuple[Vector, Vector]:
    bpy.context.view_layer.update()
    mn = Vector((1e18, 1e18, 1e18))
    mx = Vector((-1e18, -1e18, -1e18))
    found = False
    for obj in objects:
        if obj is None or obj.type != "MESH":
            continue
        matrix = obj.matrix_world
        for corner in obj.bound_box:
            point = matrix @ Vector(corner)
            for i in range(3):
                mn[i] = min(mn[i], point[i])
                mx[i] = max(mx[i], point[i])
            found = True
    if not found:
        raise ValueError("world_bbox received no mesh objects")
    return mn, mx


def _bbox_corners(mn: Vector, mx: Vector) -> list[Vector]:
    return [
        Vector((x, y, z))
        for x in (mn.x, mx.x)
        for y in (mn.y, mx.y)
        for z in (mn.z, mx.z)
    ]


def _project_extents(
    points: Sequence[Vector],
    cam_pos: Vector,
    quat,
    tan_h: float,
    tan_v: float,
):
    inv = quat.to_matrix().inverted()
    width_min = 1e18
    width_max = -1e18
    height_min = 1e18
    height_max = -1e18
    depth_sum = 0.0
    for point in points:
        local = inv @ (point - cam_pos)
        depth = -local.z
        if depth <= 1e-6:
            return None
        nx = (local.x / depth) / (2.0 * tan_h)
        ny = (local.y / depth) / (2.0 * tan_v)
        width_min = min(width_min, nx)
        width_max = max(width_max, nx)
        height_min = min(height_min, ny)
        height_max = max(height_max, ny)
        depth_sum += depth
    return {
        "width": width_max - width_min,
        "height": height_max - height_min,
        "center_x": 0.5 * (width_max + width_min),
        "center_y": 0.5 * (height_max + height_min),
        "mean_depth": depth_sum / len(points),
    }


def frame_camera(
    rig: StudioRig | None,
    objects: Iterable[bpy.types.Object] | None = None,
    *,
    bbox: tuple[Sequence[float], Sequence[float]] | None = None,
    resolution: tuple[int, int] = (2400, 1800),
    lens: float = 50.0,
    azimuth_deg: float = 225.0,
    elevation_deg: float = 40.0,
    fill_height: float = 0.76,
    max_width: float = 0.90,
    sensor_width: float = 36.0,
    ortho: bool = False,
    fstop: float | None = None,
    focus_point: Sequence[float] | None = None,
    focus_object: bpy.types.Object | None = None,
    target_shift: Sequence[float] = (0.0, 0.0, 0.0),
    name: str = "StudioCamera",
    collection=None,
):
    """Create and auto-frame a camera against the world bbox of visible parts.

    The camera is placed on a sphere around the target at azimuth (from +X)
    and elevation above the horizon, then binary-searched to fit the bbox in
    fill_height of viewport height while keeping width within max_width.
    """
    scene = bpy.context.scene
    scene.render.resolution_x = int(resolution[0])
    scene.render.resolution_y = int(resolution[1])
    scene.render.resolution_percentage = 100
    aspect = resolution[0] / float(resolution[1])

    if bbox is not None:
        mn = Vector(bbox[0])
        mx = Vector(bbox[1])
    else:
        mn, mx = world_bbox(objects or [])
    points = _bbox_corners(mn, mx)
    target = (mn + mx) * 0.5 + Vector(target_shift)

    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = float(lens)
    cam_data.sensor_width = float(sensor_width)
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.clip_start = 0.005
    cam_data.clip_end = 100.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    if collection is not None:
        collection.objects.link(cam_obj)
    else:
        scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    az = math.radians(azimuth_deg)
    el = math.radians(elevation_deg)
    direction = Vector(
        (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
    )
    tan_h = (sensor_width * 0.5) / lens
    tan_v = tan_h / aspect

    if ortho:
        cam_data.type = "ORTHO"
        # Use an arbitrary camera position along the viewing direction; only
        # orientation and ortho_scale control the image.
        quat = look_at_quaternion(target + direction, target)
        inv = quat.to_matrix().inverted()
        xs = []
        ys = []
        for p in points:
            local = inv @ (p - target)
            xs.append(local.x)
            ys.append(local.y)
        ext_w = max(xs) - min(xs)
        ext_h = max(ys) - min(ys)
        cam_data.ortho_scale = max(ext_w / max_width, ext_h / fill_height)
        cam_pos = target + direction * 1.2
        quat = look_at_quaternion(cam_pos, target)
        cam_obj.location = cam_pos
        cam_obj.rotation_euler = quat.to_euler()
        w_frac = ext_w / cam_data.ortho_scale
        h_frac = ext_h / cam_data.ortho_scale
        info = {
            "lens": lens,
            "ortho": True,
            "ortho_scale": cam_data.ortho_scale,
            "distance": 1.2,
            "width_fill": w_frac,
            "height_fill": h_frac,
            "bbox_min": list(mn),
            "bbox_max": list(mx),
            "target": list(target),
        }
    else:
        cam_data.type = "PERSP"
        work_target = target.copy()

        def solve_distance(
            work_target: Vector,
        ) -> tuple[float, object] | tuple[None, None]:
            low, high = 0.02, 60.0
            best = None
            best_ext = None
            for _ in range(52):
                mid = 0.5 * (low + high)
                pos = work_target + direction * mid
                quat = look_at_quaternion(pos, work_target)
                ext = _project_extents(points, pos, quat, tan_h, tan_v)
                if ext is None:
                    low = mid
                    continue
                if ext["width"] <= max_width and ext["height"] <= fill_height:
                    high = mid
                    best = mid
                    best_ext = ext
                else:
                    low = mid
            return best, best_ext

        distance, ext = solve_distance(work_target)
        if distance is None:
            raise RuntimeError("Auto-framing failed to find a valid camera distance")

        # Recenter the projected bbox, then solve distance once more.
        for _ in range(3):
            pos = work_target + direction * distance
            quat = look_at_quaternion(pos, work_target)
            ext = _project_extents(points, pos, quat, tan_h, tan_v)
            if ext is None:
                break
            rot = quat.to_matrix()
            cam_right = rot @ Vector((1.0, 0.0, 0.0))
            cam_up = rot @ Vector((0.0, 1.0, 0.0))
            shift = cam_right * (
                ext["center_x"] * 2.0 * tan_h * ext["mean_depth"]
            ) + cam_up * (ext["center_y"] * 2.0 * tan_v * ext["mean_depth"])
            if abs(ext["center_x"]) < 1e-4 and abs(ext["center_y"]) < 1e-4:
                break
            work_target = work_target + shift
            new_dist, new_ext = solve_distance(work_target)
            if new_dist is None:
                break
            distance, ext = new_dist, new_ext

        cam_pos = work_target + direction * distance
        quat = look_at_quaternion(cam_pos, work_target)
        cam_obj.location = cam_pos
        cam_obj.rotation_euler = quat.to_euler()
        target = work_target
        info = {
            "lens": lens,
            "ortho": False,
            "distance": distance,
            "width_fill": ext["width"],
            "height_fill": ext["height"],
            "bbox_min": list(mn),
            "bbox_max": list(mx),
            "target": list(target),
            "camera_position": list(cam_pos),
        }

    if fstop is not None and not ortho:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = float(fstop)
        cam_data.dof.aperture_blades = 7
        if focus_point is not None:
            fp = Vector(focus_point)
        elif focus_object is not None:
            fmn, fmx = world_bbox([focus_object])
            fp = (fmn + fmx) * 0.5
        else:
            fp = target
        forward = (target - cam_obj.location).normalized()
        focus_distance = max(0.05, (fp - cam_obj.location).dot(forward))
        cam_data.dof.focus_distance = focus_distance
        cam_data.dof.focus_object = None
        info["fstop"] = fstop
        info["focus_distance"] = focus_distance
        info["focus_point"] = list(fp)

    return cam_obj, info


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------


def convert_png_to_webp(
    png_path: str | os.PathLike, webp_path: str | os.PathLike, quality: int = 90
) -> None:
    png_path = Path(png_path)
    webp_path = Path(webp_path)
    webp_path.parent.mkdir(parents=True, exist_ok=True)
    cwebp = shutil.which("cwebp")
    if cwebp:
        subprocess.run(
            [
                cwebp,
                "-quiet",
                "-q",
                str(quality),
                "-m",
                "6",
                "-alpha_q",
                "100",
                "-metadata",
                "none",
                str(png_path),
                "-o",
                str(webp_path),
            ],
            check=True,
        )
        return
    from PIL import Image

    with Image.open(png_path) as img:
        img.save(webp_path, "WEBP", quality=quality, method=6)


def render_still(
    rig: StudioRig,
    camera: bpy.types.Object | None,
    png_path: str | os.PathLike,
    resolution: tuple[int, int],
    *,
    webp_path: str | os.PathLike | None = None,
    transparent: bool = False,
    samples: int | None = None,
    webp_quality: int | None = None,
    hide_objects: Sequence[bpy.types.Object] | None = None,
) -> dict:
    """Render one still to PNG and optionally a WebP q90 copy."""
    scene = bpy.context.scene
    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.resolution_x = int(resolution[0])
    scene.render.resolution_y = int(resolution[1])
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = bool(transparent)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = RENDER_SPEC["png_compression"]
    if samples is not None:
        scene.cycles.samples = int(samples)
    if camera is not None:
        scene.camera = camera

    previous_visibility: dict[bpy.types.Object, bool] = {}
    hidden_list: list[bpy.types.Object] = []
    if hide_objects:
        hidden_list.extend(hide_objects)
    if transparent and rig is not None and rig.cyc is not None:
        hidden_list.append(rig.cyc)
    for obj in hidden_list:
        if obj is not None:
            previous_visibility[obj] = obj.hide_render
            obj.hide_render = True

    scene.render.filepath = str(png_path)
    started = time.time()
    bpy.ops.render.render(write_still=True)
    elapsed = time.time() - started

    for obj, was_hidden in previous_visibility.items():
        obj.hide_render = was_hidden

    result = {
        "png": str(png_path),
        "resolution": [int(resolution[0]), int(resolution[1])],
        "transparent": bool(transparent),
        "samples": int(scene.cycles.samples),
        "elapsed_s": round(elapsed, 2),
        "png_bytes": png_path.stat().st_size if png_path.exists() else 0,
    }

    if webp_path is not None:
        webp_path = Path(webp_path)
        convert_png_to_webp(
            png_path, webp_path, quality=webp_quality or RENDER_SPEC["webp_quality"]
        )
        result["webp"] = str(webp_path)
        result["webp_bytes"] = webp_path.stat().st_size if webp_path.exists() else 0
    return result


def verify_image(path: str | os.PathLike) -> dict:
    """Read back PNG dimensions and color type with the standard library."""
    import struct

    path = Path(path)
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return {"path": str(path), "format": "WEBP", "bytes": len(data)}
        raise ValueError(f"Unsupported image header: {path}")
    width, height, bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    modes = {0: "L", 2: "RGB", 3: "P", 4: "LA", 6: "RGBA"}
    return {
        "path": str(path),
        "format": "PNG",
        "size": [width, height],
        "mode": modes.get(color_type, str(color_type)),
        "bit_depth": bit_depth,
        "bytes": len(data),
    }


__all__ = [
    "MM",
    "RESOLUTION_SHAPES",
    "RENDER_SPEC",
    "STUDIO_PRESETS",
    "MATERIAL_KEYS",
    "StudioRig",
    "reset_scene",
    "configure_render",
    "build_material_library",
    "fluid_with_gradient",
    "assign_material",
    "import_glb",
    "build_studio",
    "world_bbox",
    "frame_camera",
    "render_still",
    "convert_png_to_webp",
    "verify_image",
    "hex_to_linear_rgb",
    "hex_to_linear_rgba",
    "kelvin_to_linear_rgb",
]
