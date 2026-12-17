#!/usr/bin/env python3
"""Generate the explicit SolidCraft core command scripts for V2 and V3."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORE_HEIGHT = "base_height - base_floor_t + 0.1 mm"
CORE_Z_CENTER = "(base_floor_t - 0.1 mm + base_height) / 2"
CORE_Z_START = "base_floor_t - 0.1 mm"


def box_feature(name, length, width, center):
    return {
        "command": "solid.box",
        "params": {
            "length": length,
            "width": width,
            "height": CORE_HEIGHT,
            "center": center,
            "operation": "join",
            "targets": ["coldplate_base"],
            "name": name,
        },
    }


def cylinder_feature(name, diameter, base):
    return {
        "command": "solid.cylinder",
        "params": {
            "diameter": diameter,
            "height": CORE_HEIGHT,
            "base": base,
            "operation": "join",
            "targets": ["coldplate_base"],
            "name": name,
        },
    }


def build_v2_parallel():
    commands = []
    for index, y in enumerate(range(-35, 36, 7), start=1):
        commands.append(
            box_feature(
                f"Fin{index}Stem",
                "2 * (header_inner_x - fin_tip_r)",
                "par_fin_t",
                [0, f"{y} mm", CORE_Z_CENTER],
            )
        )
        commands.append(
            cylinder_feature(
                f"Fin{index}EndL",
                "2 * fin_tip_r",
                ["-(header_inner_x - fin_tip_r)", f"{y} mm", CORE_Z_START],
            )
        )
        commands.append(
            cylinder_feature(
                f"Fin{index}EndR",
                "2 * fin_tip_r",
                ["header_inner_x - fin_tip_r", f"{y} mm", CORE_Z_START],
            )
        )
    return {"commands": commands}


def build_v3_pinfin():
    commands = []
    index = 0
    for x in (-40, -24, -8, 8, 24, 40):
        for y in (-30, -20, -10, 0, 10, 20, 30):
            index += 1
            commands.append(
                cylinder_feature(
                    f"Pin{index:02d}",
                    "pin_d",
                    [f"{x} mm", f"{y} mm", CORE_Z_START],
                )
            )
    for x in (-48, -32, -16, 0, 16, 32, 48):
        for y in (-35, -25, -15, -5, 5, 15, 25, 35):
            index += 1
            commands.append(
                cylinder_feature(
                    f"Pin{index:02d}",
                    "pin_d",
                    [f"{x} mm", f"{y} mm", CORE_Z_START],
                )
            )
    assert index == 98, index
    return {"commands": commands}


def main():
    outputs = {
        "variant_v2_01_core.json": build_v2_parallel(),
        "variant_v3_01_core.json": build_v3_pinfin(),
    }
    for filename, payload in outputs.items():
        path = ROOT / filename
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {path} with {len(payload['commands'])} commands")


if __name__ == "__main__":
    main()
