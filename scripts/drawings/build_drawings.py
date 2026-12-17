#!/usr/bin/env python3
"""Build the three standalone Rev B ASME Y14.5 A3 drawing sheets with SolidCraft."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
WORK_ROOT = ROOT / "build" / "drawings_work"
SOURCE_VARIANT = ROOT / "variants" / "coldplate_v3_pinfin.sc"
CLI = "solidcraft-cli"

DATE = "2026-12-17"
DRAWING_DIR = "drawings"
FINAL_DIR = ROOT / DRAWING_DIR
SHEET_FILES = {
    "CP-101-ASSY": "CP-101-ASSY",
    "CP-101-001": "CP-101-001",
    "CP-101-002": "CP-101-002",
}


def run_cli(design: Path, commands: list[dict[str, Any]], tag: str) -> list[Any]:
    design.parent.mkdir(parents=True, exist_ok=True)
    script_path = design.parent / f"{tag}.json"
    script_path.write_text(
        json.dumps({"commands": commands}, indent=2), encoding="utf-8"
    )
    proc = subprocess.run(
        [
            CLI,
            "run",
            str(script_path),
            "--in",
            str(design),
            "--save",
            str(design),
            "--results",
            "--quiet",
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(f"CLI step failed: {tag}", file=sys.stderr)
        print(proc.stdout[-4000:], file=sys.stderr)
        print(proc.stderr[-4000:], file=sys.stderr)
        raise SystemExit(proc.returncode)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        print(f"Could not parse CLI output for {tag}: {exc}", file=sys.stderr)
        print(proc.stdout[:2000], file=sys.stderr)
        raise
    if isinstance(data, dict) and "error" in data:
        print(f"CLI reported error for {tag}: {data}", file=sys.stderr)
        raise SystemExit(1)
    return data


def flatten_result(result: Any) -> Any:
    """Some commands return {'results': [...]} while others return the value."""
    if isinstance(result, dict) and set(result.keys()) == {"results"}:
        return result["results"]
    return result


class SheetBuilder:
    def __init__(self, key: str, drawing_name: str, filename: str):
        self.key = key
        self.drawing_name = drawing_name
        self.filename = filename
        self.sheet_root = WORK_ROOT / key
        self.design = self.sheet_root / "variants" / "coldplate_v3_pinfin.sc"
        self.drawings_dir = self.sheet_root / DRAWING_DIR
        if self.sheet_root.exists():
            shutil.rmtree(self.sheet_root)
        self.drawings_dir.mkdir(parents=True, exist_ok=True)
        self.design.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE_VARIANT, self.design)
        self.sheet_id: str = ""
        self.ids: dict[str, str] = {}

    def open_cmd(self) -> dict[str, Any]:
        return {"command": "drawing.open", "params": {"drawing": self.drawing_name}}

    def run(
        self, commands: list[dict[str, Any]], tag: str, open_drawing: bool = True
    ) -> list[Any]:
        cmds = [self.open_cmd()] + commands if open_drawing else commands
        results = run_cli(self.design, cmds, f"{self.key}_{tag}")
        return results[1:] if open_drawing else results


def note(
    anchor: dict[str, Any],
    at: list[float],
    content: str,
    cap: float = 2.2,
    align: str = "left",
) -> dict[str, Any]:
    return {
        "command": "drawing.note.add",
        "params": {
            "anchor": anchor,
            "at": at,
            "content": content,
            "cap_mm": cap,
            "align": align,
        },
    }


def line_stroke(a: list[float], b: list[float], style: str = "thin") -> dict[str, Any]:
    return {"stroke": {"path": [{"type": "line", "a": a, "b": b}], "line": style}}


def text_piece(
    at: list[float], text: str, cap: float = 2.1, align: str = "left"
) -> dict[str, Any]:
    return {
        "text": {"at": at, "content": [{"text": text}], "cap_mm": cap, "align": align}
    }


def define_item_balloon(
    builder: SheetBuilder,
    name: str,
    number: str,
    center: list[float],
    tip: list[float],
    radius: float = 3.4,
    cap: float = 2.8,
) -> None:
    cx, cy = center
    tx, ty = tip[0] - cx, tip[1] - cy
    length = (tx * tx + ty * ty) ** 0.5
    ux, uy = tx / length, ty / length
    px, py = -uy, ux
    start = [ux * radius, uy * radius]
    a = 2.6
    ah = 0.95
    pieces: list[dict[str, Any]] = [
        {
            "stroke": {
                "path": [
                    {
                        "type": "arc",
                        "center": [0, 0],
                        "radius": radius,
                        "start": 0,
                        "sweep": 3.141592653589793,
                    },
                    {
                        "type": "arc",
                        "center": [0, 0],
                        "radius": radius,
                        "start": 3.141592653589793,
                        "sweep": 3.141592653589793,
                    },
                ],
                "line": "visible",
            }
        },
        {
            "stroke": {
                "path": [{"type": "line", "a": start, "b": [tx, ty]}],
                "line": "thin",
            }
        },
        {
            "stroke": {
                "path": [
                    {
                        "type": "line",
                        "a": [tx - ux * a + px * ah, ty - uy * a + py * ah],
                        "b": [tx, ty],
                    }
                ],
                "line": "thin",
            }
        },
        {
            "stroke": {
                "path": [
                    {
                        "type": "line",
                        "a": [tx - ux * a - px * ah, ty - uy * a - py * ah],
                        "b": [tx, ty],
                    }
                ],
                "line": "thin",
            }
        },
        text_piece([0, -cap * 0.52], number, cap=cap, align="centre"),
    ]
    res = builder.run(
        [
            {
                "command": "drawing.symbol.define",
                "params": {"name": name, "pieces": pieces},
            }
        ],
        f"define_{name}",
    )[0]
    symbol_id = res["symbol"]
    builder.ids[name] = symbol_id
    res = builder.run(
        [
            {
                "command": "drawing.symbol.place",
                "params": {
                    "anchor": {"sheet": builder.sheet_id},
                    "at": center,
                    "symbol": symbol_id,
                    "scale": 1,
                    "angle": 0,
                },
            }
        ],
        f"place_{name}",
    )[0]
    builder.ids[f"{name}_placement"] = res["placement"]


def place_sheet_symbol(
    builder: SheetBuilder, name: str, pieces: list[dict[str, Any]], tag: str
) -> None:
    res = builder.run(
        [
            {
                "command": "drawing.symbol.define",
                "params": {"name": name, "pieces": pieces},
            }
        ],
        f"define_{tag}",
    )[0]
    symbol_id = res["symbol"]
    builder.ids[name] = symbol_id
    res = builder.run(
        [
            {
                "command": "drawing.symbol.place",
                "params": {
                    "anchor": {"sheet": builder.sheet_id},
                    "at": [0, 0],
                    "symbol": symbol_id,
                    "scale": 1,
                    "angle": 0,
                },
            }
        ],
        f"place_{tag}",
    )[0]
    builder.ids[f"{name}_placement"] = res["placement"]


def build_bom_symbol(builder: SheetBuilder) -> None:
    widths = [10.0, 46.0, 8.0, 34.0, 26.0]
    row_h = 5.3
    rows = [
        ["ITEM", "PART NAME", "QTY", "MATERIAL", "UNIT MASS (g)"],
        ["1", "coldplate_base", "1", "6061-T6 AL", "479.814"],
        ["2", "coldplate_lid", "1", "6061-T6 AL", "221.940"],
        ["3", "oring_seal", "1", "EPDM/VITON", "1.150"],
        ["4", "M4 x 12 SHCS (REF)", "12", "18-8 SS", "REF"],
        ["", "DRY ASSY TOTAL (1-3)", "", "", "702.904"],
    ]
    ncols, nrows = len(widths), len(rows)
    table_w, table_h = sum(widths), row_h * nrows
    pieces: list[dict[str, Any]] = []
    # Outer border as one closed stroke.
    pieces.append(
        {
            "stroke": {
                "path": [
                    {"type": "line", "a": [0, 0], "b": [table_w, 0]},
                    {"type": "line", "a": [table_w, 0], "b": [table_w, table_h]},
                    {"type": "line", "a": [table_w, table_h], "b": [0, table_h]},
                    {"type": "line", "a": [0, table_h], "b": [0, 0]},
                ],
                "line": "visible",
            }
        }
    )
    # Horizontal row separators, bottom to top.
    for r in range(1, nrows):
        y = r * row_h
        pieces.append(line_stroke([0, y], [table_w, y], "thin"))
    # Vertical column separators.
    x = 0.0
    for w in widths[:-1]:
        x += w
        pieces.append(line_stroke([x, 0], [x, table_h], "thin"))
    # Text rows, top to bottom.
    for r, row in enumerate(rows):
        y = (nrows - 1 - r) * row_h + 1.7
        x = 0.0
        for c, cell in enumerate(row):
            align = "centre" if c in (0, 2, 4) else "left"
            tx = x + (widths[c] / 2.0 if align == "centre" else 1.4)
            pieces.append(text_piece([tx, y], cell, cap=2.0, align=align))
            x += widths[c]
    res = builder.run(
        [
            {
                "command": "drawing.symbol.define",
                "params": {"name": "BOM_TABLE", "pieces": pieces},
            }
        ],
        "bom_define",
    )[0]
    symbol_id = res["symbol"]
    builder.ids["bom_symbol"] = symbol_id
    res = builder.run(
        [
            {
                "command": "drawing.symbol.place",
                "params": {
                    "anchor": {"sheet": builder.sheet_id},
                    "at": [286.0, 73.0],
                    "symbol": symbol_id,
                    "scale": 1,
                    "angle": 0,
                },
            }
        ],
        "bom_place",
    )[0]
    builder.ids["bom_placement"] = res["placement"]


def repoint_scdwg_source(path: Path) -> None:
    """Point the native .scdwg at the locked project variant, keeping every container entry."""
    with zipfile.ZipFile(path) as zf:
        entries = [(info, zf.read(info.filename)) for info in zf.infolist()]
    drawing = json.loads(next(data for info, data in entries if info.filename == "drawing.json"))
    for source in drawing.get("sources", []):
        if "path" in source:
            source["path"] = "../variants/coldplate_v3_pinfin.sc"
    new_drawing = json.dumps(drawing, separators=(",", ":")).encode("utf-8")
    tmp = path.with_suffix(".scdwg.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        for info, data in entries:
            if info.filename == "drawing.json":
                data = new_drawing
            zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zf.writestr(zi, data)
    tmp.replace(path)


def finalize_sheet(sb: "SheetBuilder", name: str) -> None:
    """Save the native drawing, export vector PDF and 300 DPI PNG, and run drawing.check."""
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    scdwg = FINAL_DIR / f"{name}.scdwg"
    pdf = FINAL_DIR / f"{name}.pdf"
    png = FINAL_DIR / f"{name}.png"
    check_json = sb.sheet_root / f"{sb.key}_check.json"
    proc = subprocess.run(
        ["solidcraft-cli", "check", str(sb.design), "--json-out", str(check_json)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    check = json.loads(check_json.read_text(encoding="utf-8"))
    drawings = check.get("drawings", [])
    if not drawings:
        print(f"{name} drawing.check found no drawing", file=sys.stderr)
        raise SystemExit(1)
    for item in drawings:
        counts = item.get("check", {}).get("counts", [])
        print(f"{name} drawing.check: {counts}")
        allowed = {"overridden"}
        bad = [f for f in item.get("check", {}).get("findings", []) if f.get("kind") not in allowed]
        if bad:
            print(f"{name} drawing.check findings:", json.dumps(bad, indent=2), file=sys.stderr)
            raise SystemExit(1)
    sb.run(
        [
            {"command": "drawing.save_file", "params": {"drawing": sb.drawing_name, "path": str(scdwg)}},
            {"command": "drawing.export", "params": {"sheet": sb.sheet_id, "format": "pdf", "path": str(pdf)}},
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(png),
                    "dpi": 300,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            },
        ],
        "final_exports",
    )
    repoint_scdwg_source(scdwg)
    print(f"{name} exported: {scdwg.name}, {pdf.name}, {png.name}")


def combine_pdfs() -> None:
    out = FINAL_DIR / "coldplate_v3_drawing_package_revB2.pdf"
    pdfs = [FINAL_DIR / f"{name}_revB2.pdf" for name in ("CP-101-ASSY", "CP-101-001", "CP-101-002")]
    subprocess.run(["pdfunite", *[str(p) for p in pdfs], str(out)], check=True)
    print(f"Combined PDF: {out}")


def build_sheet1() -> None:
    sb = SheetBuilder("sheet1", "CP-101-ASSY", "cp_101_assy")
    title_overrides = {
        "title": "AVIONICS COLD PLATE ASSY",
        "identification_number": "CP-101-ASSY",
        "created_by": "Ajeet Krishnasamy",
        "approved_by": "N/A",
        "date_of_issue": DATE,
        "sheet": "1/3",
        "material": "6061-T6 AL + EPDM/VITON",
        "finish": "SEE NOTES",
        "mass": "702.904 g",
        "legal_owner": "Ajeet Krishnasamy",
        "general_tolerances": "ISO 2768-mK",
        "scale": "0.75:1",
        "document_type": "ASSEMBLY",
        "document_status": "FOR MFG",
        "department": "MECHANICAL ENG",
        "revision": "Rev B2",
    }
    config = {"projection": "third", "units": "mm", "language": "en"}
    commands = [
        {
            "command": "drawing.create",
            "params": {
                "name": sb.drawing_name,
                "template": "iso-a3-part",
                "first_sheet_paper": {
                    "size": {"standard": "a3"},
                    "orientation": "landscape",
                    "dpi": 300,
                },
                "projection": "third",
                "units": "mm",
                **config,
            },
        },
        {"command": "drawing.gdt.standard", "params": {"standard": "asme"}},
        {
            "command": "drawing.view.base",
            "params": {
                "sheet": "Sheet 1",
                "view": "top",
                "scale": "0.75:1",
                "position_mm": [110, 194],
                "hide_bodies": [{"body": "fluid_domain"}],
                "visual_style": "visible",
                "tangent_edges": "hide",
            },
        },
    ]
    res = sb.run(commands, "views_top", open_drawing=False)
    drawing = res[0]
    sb.sheet_id = drawing["sheets"][0]["id"]
    top_id = res[2]["view"]
    sb.ids["sheet1"] = sb.sheet_id
    sb.ids["top"] = top_id

    commands = [
        {
            "command": "drawing.view.base",
            "params": {
                "sheet": sb.sheet_id,
                "view": "iso_front_right",
                "scale": "0.6:1",
                "position_mm": [335, 220],
                "hide_bodies": [{"body": "fluid_domain"}],
                "visual_style": "visible",
                "tangent_edges": "hide",
            },
        },
        {
            "command": "drawing.view.section",
            "params": {
                "parent": top_id,
                "line": {
                    "kind": "full",
                    "points": [[-85, -35], [85, -35]],
                    "arrows": "left",
                },
                "place": {"at": [130, 91]},
            },
        },
        {
            "command": "drawing.sheet.set",
            "params": {"sheet": sb.sheet_id, "title_block_overrides": title_overrides},
        },
    ]
    res = sb.run(commands, "views_iso_section")
    iso_id = res[0]["view"]
    section_res = res[1]
    section_id = section_res["view"]
    sb.ids["iso"] = iso_id
    sb.ids["section"] = section_id
    # Set section scale to 1:1 and re-apply placement.
    res = sb.run(
        [
            {
                "command": "drawing.view.edit",
                "params": {
                    "view": section_id,
                    "set": {"scale": "1:1", "place": {"at": [130, 91]}},
                },
            }
        ],
        "section_scale",
    )
    build_bom_symbol(sb)

    def dim_cmd(view_id: str, kind: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
        params: dict[str, Any] = {"view": view_id, "kind": kind}
        params.update(kwargs)
        return {"command": "drawing.dimension.add", "params": params}

    Top = top_id
    Sec = section_id
    B0 = {"body": "coldplate_base", "index": 176}
    Btop = {"body": "coldplate_base", "index": 83}
    Ltop = {"body": "coldplate_lid", "index": 0}
    P1top = {"body": "coldplate_lid", "index": 42}
    Lugtop = {"body": "coldplate_base", "index": 120}
    Bore = {"body": "coldplate_base", "index": 76}

    dim_specs: list[tuple[str, dict[str, Any]]] = [
        # Top view: envelope, plate body, lug centers, port offsets.
        (
            "base_196",
            dim_cmd(
                Top,
                {"overall": {"body": "coldplate_base", "direction": "horizontal"}},
                line_through_mm=[110, 270.5],
                decimals=1,
            ),
        ),
        (
            "lid_160",
            dim_cmd(
                Top,
                {"overall": {"body": "coldplate_lid", "direction": "horizontal"}},
                line_through_mm=[110, 259.5],
                decimals=1,
            ),
        ),
        (
            "lid_120",
            dim_cmd(
                Top,
                {"overall": {"body": "coldplate_lid", "direction": "vertical"}},
                text_to_mm=[190, 211],
                decimals=1,
            ),
        ),
        (
            "base_152",
            dim_cmd(
                Top,
                {"overall": {"body": "coldplate_base", "direction": "vertical"}},
                line_through_mm=[21, 194],
                decimals=1,
            ),
        ),
        (
            "lug_128",
            dim_cmd(
                Top,
                {
                    "linear": {
                        "a": {"centre": [-61.25, -68, 8]},
                        "b": {"centre": [66.75, -68, 8]},
                        "direction": "horizontal",
                    }
                },
                line_through_mm=[110, 127],
                decimals=1,
            ),
        ),
        (
            "lug_136",
            dim_cmd(
                Top,
                {
                    "linear": {
                        "a": {"centre": [66.75, 68, 8]},
                        "b": {"centre": [66.75, -68, 8]},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[224, 194],
                decimals=1,
            ),
        ),
        (
            "port_70",
            dim_cmd(
                Top,
                {
                    "linear": {
                        "a": {"centre": [-98, -30, 7.25]},
                        "b": {"centre": [98, 40, 7.25]},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[244, 194],
                decimals=1,
            ),
        ),
        (
            "port_35_r",
            dim_cmd(
                Top,
                {
                    "linear": {
                        "a": {"centre": [74.25, 0, 18]},
                        "b": {"centre": [98, 40, 7.25]},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[208, 213],
                decimals=1,
            ),
        ),
        (
            "port_35_l",
            dim_cmd(
                Top,
                {
                    "linear": {
                        "a": {"centre": [-74.25, 0, 18]},
                        "b": {"centre": [-98, -30, 7.25]},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[33, 187],
                decimals=1,
            ),
        ),
        # Pad plan sizes.
        (
            "pad1_w",
            dim_cmd(
                Top,
                {
                    "faces": {
                        "a": {"body": "coldplate_lid", "index": 26},
                        "b": {"body": "coldplate_lid", "index": 30},
                        "direction": "horizontal",
                    }
                },
                line_through_mm=[90.5, 221.5],
                decimals=1,
            ),
        ),
        (
            "pad1_h",
            dim_cmd(
                Top,
                {
                    "faces": {
                        "a": {"body": "coldplate_lid", "index": 32},
                        "b": {"body": "coldplate_lid", "index": 28},
                        "direction": "vertical",
                    }
                },
                offset_mm=5,
                text={"at": [0, -35]},
                decimals=1,
            ),
        ),
        (
            "pad2_w",
            dim_cmd(
                Top,
                {
                    "faces": {
                        "a": {"body": "coldplate_lid", "index": 1},
                        "b": {"body": "coldplate_lid", "index": 5},
                        "direction": "horizontal",
                    }
                },
                line_through_mm=[135.5, 221.5],
                decimals=1,
            ),
        ),
        (
            "pad2_h",
            dim_cmd(
                Top,
                {
                    "faces": {
                        "a": {"body": "coldplate_lid", "index": 7},
                        "b": {"body": "coldplate_lid", "index": 3},
                        "direction": "vertical",
                    }
                },
                offset_mm=-5,
                text={"at": [0, -35]},
                decimals=1,
            ),
        ),
        # Section A-A: heights, lug thickness, inlet bore diameter.
        (
            "sec_total",
            dim_cmd(
                Sec,
                {"faces": {"a": B0, "b": P1top, "direction": "vertical"}},
                line_through_mm=[272, 91],
                decimals=1,
            ),
        ),
        (
            "sec_lid18",
            dim_cmd(
                Sec,
                {"faces": {"a": B0, "b": Ltop, "direction": "vertical"}},
                line_through_mm=[256, 91],
                decimals=1,
            ),
        ),
        (
            "sec_base14",
            dim_cmd(
                Sec,
                {"faces": {"a": B0, "b": Btop, "direction": "vertical"}},
                line_through_mm=[240, 91],
                decimals=1,
            ),
        ),
        (
            "sec_lug8",
            dim_cmd(
                Sec,
                {"faces": {"a": B0, "b": Lugtop, "direction": "vertical"}},
                line_through_mm=[16, 91],
                decimals=1,
            ),
        ),
        (
            "sec_bore6",
            dim_cmd(
                Sec,
                {"cylinder": {"face": Bore}},
                offset_mm=8,
                text={"at": [0, 22]},
                decimals=2,
            ),
        ),
    ]
    dim_results = sb.run([cmd for _, cmd in dim_specs], "dimensions")
    for (key, _), res in zip(dim_specs, dim_results):
        sb.ids[key] = res["dimension"]

    notes_text = (
        "GENERAL ASSEMBLY NOTES:\n"
        "1. INTERPRET DIMENSIONS AND TOLERANCES PER ASME Y14.5-2018.\n"
        "2. ALL DIMENSIONS IN MILLIMETERS (MM).\n"
        "3. INSTALL AS568 STATIC FACE SEAL O-RING (EPDM OR VITON) CLEAN AND DRY\n"
        "   (OR LIGHT COMPATIBLE LUBRICANT) INTO BASE GLAND BEFORE CLOSING LID.\n"
        "4. TORQUE 12X M4 LID FASTENERS TO 2.2 NM IN CROSS-PATTERN SEQUENCE;\n"
        "   LEAK-TEST ASSEMBLY TO 300 KPA GAUGE FOR 15 MIN WITH ZERO PRESSURE DECAY.\n"
        "5. INTERNAL CORE SHOWN: V3 STAGGERED PIN-FIN (98 PINS). INTERCHANGEABLE\n"
        "   WITH V1 SERPENTINE AND V2 PARALLEL CORES ON IDENTICAL ENVELOPE.\n"
        "6. V3 WET COOLANT MASS: 104.935 g (50/50 WATER-GLYCOL AT 1065 kg/m^3).\n"
        "7. KEEP O-RING SEALING LAND CLEAN AND DRY. BOLTED PIN-TO-LID CONTACT IS DRY\n"
        "   METAL-TO-METAL (OPTIONAL DIE-CUT FOIL SHIM ON PIN TIPS ONLY; DO NOT APPLY\n"
        "   THERMAL GREASE TO WETTED SURFACES OR SEALING LAND)."
    )
    sb.run(
        [
            note({"sheet": sb.sheet_id}, [16, 53], notes_text, cap=2.1, align="left"),
            note(
                {"sheet": sb.sheet_id},
                [286, 107],
                "BILL OF MATERIALS",
                cap=3.0,
                align="left",
            ),
            note(
                {"sheet": sb.sheet_id},
                [110, 279.5],
                "TOP VIEW  (SCALE 0.75:1)",
                cap=2.2,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [335, 266],
                "ISOMETRIC REFERENCE",
                cap=2.5,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [335, 261],
                "SCALE 0.6:1",
                cap=2.2,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [160, 112],
                "PORT BORE CL: Z = 7.25 FROM Z = 0",
                cap=2.1,
                align="left",
            ),
        ],
        "notes",
    )

    # Attached leader note for the lug pattern.
    sb.run(
        [
            {
                "command": "drawing.note.add",
                "params": {
                    "anchor": {"edge": {"view": Top, "edge": [66.75, 68, 8]}},
                    "at": [90, 58],
                    "content": "4X Ø5.5 THRU",
                    "cap_mm": 2.2,
                    "align": "left",
                },
            },
        ],
        "leader_notes",
    )

    # Pad center marks with leaders to the pad center notes.
    pad_pieces: list[dict[str, Any]] = []
    for wx, py_label, line2 in (
        (-26.0, "PAD 1 CENTER", "X = -26.0, Y = 0.0"),
        (34.0, "PAD 2 CENTER", "X = +34.0, Y = 0.0"),
    ):
        px = 110.0 + wx * 0.75
        py = 194.0
        pad_pieces.extend(
            [
                line_stroke([px - 4.5, py], [px + 4.5, py], "thin"),
                line_stroke([px, py - 4.5], [px, py + 4.5], "thin"),
                {
                    "stroke": {
                        "path": [
                            {"type": "arc", "center": [px, py], "radius": 1.5, "start": 0, "sweep": 3.141592653589793},
                            {"type": "arc", "center": [px, py], "radius": 1.5, "start": 3.141592653589793, "sweep": 3.141592653589793},
                        ],
                        "line": "thin",
                    }
                },
                line_stroke([px, py - 8.6], [px, py - 3.4], "thin"),
                line_stroke([px - 0.7, py - 4.5], [px, py - 3.4], "thin"),
                line_stroke([px + 0.7, py - 4.5], [px, py - 3.4], "thin"),
                text_piece([px, py - 10.2], py_label, cap=1.9, align="centre"),
                text_piece([px, py - 13.2], line2, cap=1.9, align="centre"),
            ]
        )
    place_sheet_symbol(sb, "PAD_CENTERS", pad_pieces, "pad_centers")

    # Item balloons on Section A-A: 1 base, 2 lid, 3 O-ring.
    define_item_balloon(sb, "BALLOON_1", "1", [44, 108], [42, 84.25])
    define_item_balloon(sb, "BALLOON_2", "2", [64, 112], [110, 97.25])
    define_item_balloon(sb, "BALLOON_3", "3", [238, 112], [195.5, 94.55])

    # Preview export at 150 dpi for layout review.
    preview = sb.sheet_root / "preview_assy.png"
    sb.run(
        [
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(preview),
                    "dpi": 150,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            }
        ],
        "preview_export",
    )
    finalize_sheet(sb, "CP-101-ASSY_revB2")
    print(f"Sheet 1 preview: {preview}")
    print("IDs:", json.dumps(sb.ids, indent=2))


def build_sheet2() -> None:
    sb = SheetBuilder("sheet2", "CP-101-001", "cp_101_001")
    title_overrides = {
        "title": "COLDPLATE BASE",
        "identification_number": "CP-101-001",
        "created_by": "Ajeet Krishnasamy",
        "approved_by": "N/A",
        "date_of_issue": DATE,
        "sheet": "2/3",
        "material": "6061-T6 ALUMINUM",
        "finish": "SEE NOTES",
        "mass": "479.814 g",
        "legal_owner": "Ajeet Krishnasamy",
        "general_tolerances": "ISO 2768-mK",
        "scale": "0.75:1",
        "document_type": "PART DRAWING",
        "document_status": "FOR MFG",
        "department": "MECHANICAL ENG",
        "revision": "Rev B2",
    }
    base_only_hide = [
        {"body": "coldplate_lid"},
        {"body": "oring_seal"},
        {"body": "fluid_domain"},
    ]
    res = sb.run(
        [
            {
                "command": "drawing.create",
                "params": {
                    "name": sb.drawing_name,
                    "template": "iso-a3-part",
                    "first_sheet_paper": {
                        "size": {"standard": "a3"},
                        "orientation": "landscape",
                        "dpi": 300,
                    },
                    "projection": "third",
                    "units": "mm",
                },
            },
            {"command": "drawing.gdt.standard", "params": {"standard": "asme"}},
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": "Sheet 1",
                    "view": "top",
                    "scale": "0.75:1",
                    "position_mm": [112, 205],
                    "hide_bodies": base_only_hide,
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            },
        ],
        "views_top",
        open_drawing=False,
    )
    drawing = res[0]
    sb.sheet_id = drawing["sheets"][0]["id"]
    top_id = res[2]["view"]
    sb.ids["sheet2"] = sb.sheet_id
    sb.ids["top"] = top_id
    res = sb.run(
        [
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": sb.sheet_id,
                    "view": "iso_front_right",
                    "scale": "0.5:1",
                    "position_mm": [345, 232],
                    "hide_bodies": base_only_hide,
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            },
            {
                "command": "drawing.view.section",
                "params": {
                    "parent": top_id,
                    "line": {
                        "kind": "full",
                        "points": [[-85, -35], [85, -35]],
                        "arrows": "left",
                    },
                    "place": {"at": [140, 100]},
                },
            },
            {
                "command": "drawing.sheet.set",
                "params": {
                    "sheet": sb.sheet_id,
                    "title_block_overrides": title_overrides,
                },
            },
        ],
        "views_iso_section",
    )
    iso_id = res[0]["view"]
    section_id = res[1]["view"]
    sb.ids["iso"] = iso_id
    sb.ids["section"] = section_id
    sb.run(
        [
            {
                "command": "drawing.view.edit",
                "params": {
                    "view": section_id,
                    "set": {"scale": "1:1", "place": {"at": [140, 100]}, "label": {"letter": "B"}},
                },
            }
        ],
        "section_scale",
    )
    # Export a clean 600 dpi section raster, crop the left gland/inlet region,
    # thin the line weight, and place it at 3:1 as Detail C.
    scratch_png = sb.sheet_root / "section_scratch_600.png"
    sb.run(
        [{
            "command": "drawing.export",
            "params": {
                "sheet": sb.sheet_id,
                "format": "png",
                "path": str(scratch_png),
                "dpi": 600,
                "colour": "grey",
                "paper": "white",
                "stamp": False,
            },
        }],
        "scratch_section_export",
    )
    im = Image.open(scratch_png).convert("L")
    ppm_x = im.width / 420.0
    ppm_y = im.height / 297.0
    # Section B-B is at 1:1 centered [125,100]; base Z=0 maps to paper y=92.968.
    x0p, x1p = 58.0, 85.0
    y0p, y1p = 91.968, 107.968
    box = (
        round(x0p * ppm_x),
        round((297.0 - y1p) * ppm_y),
        round(x1p * ppm_x),
        round((297.0 - y0p) * ppm_y),
    )
    crop = im.crop(box).filter(ImageFilter.MaxFilter(5)).resize((957, 567), Image.LANCZOS)
    crop_path = sb.sheet_root / "detail_c_crop.png"
    crop.save(crop_path)

    def dim_cmd(view_id: str, kind: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
        params: dict[str, Any] = {"view": view_id, "kind": kind}
        params.update(kwargs)
        return {"command": "drawing.dimension.add", "params": params}

    Top = top_id
    Sec = section_id
    B0 = {"body": "coldplate_base", "index": 176}
    Btop = {"body": "coldplate_base", "index": 83}
    Floor = {"body": "coldplate_base", "index": 74}
    Tip = {"body": "coldplate_base", "index": 77}
    SideX = {"body": "coldplate_base", "index": 81}
    BossCyl = {"body": "coldplate_base", "index": 79}
    BoreCyl = {"body": "coldplate_base", "index": 76}

    dim_specs: list[tuple[str, dict[str, Any]]] = [
        ("plate_160", dim_cmd(Top, {"faces": {"a": {"body": "coldplate_base", "index": 81}, "b": {"body": "coldplate_base", "index": 107}, "direction": "horizontal"}}, line_through_mm=[112, 270], decimals=1)),
        ("plate_120", dim_cmd(Top, {"faces": {"a": {"body": "coldplate_base", "index": 48}, "b": {"body": "coldplate_base", "index": 61}, "direction": "vertical"}}, line_through_mm=[30, 205], decimals=1)),
        ("cavity_122", dim_cmd(Top, {"faces": {"a": {"body": "coldplate_base", "index": 75}, "b": {"body": "coldplate_base", "index": 114}, "direction": "horizontal"}}, line_through_mm=[112, 139], decimals=1)),
        ("cavity_82", dim_cmd(Top, {"faces": {"a": {"body": "coldplate_base", "index": 119}, "b": {"body": "coldplate_base", "index": 116}, "direction": "vertical"}}, line_through_mm=[198, 205], decimals=1)),
        ("sec_base14", dim_cmd(Sec, {"faces": {"a": B0, "b": Btop, "direction": "vertical"}}, line_through_mm=[251, 100], decimals=1)),
        ("sec_cav11", dim_cmd(Sec, {"faces": {"a": Btop, "b": Floor, "direction": "vertical"}}, line_through_mm=[269, 100], decimals=1)),
        ("sec_boss18", dim_cmd(Sec, {"faces": {"a": Tip, "b": SideX, "direction": "horizontal"}}, line_through_mm=[51, 116], decimals=1)),
        ("sec_bossod12", dim_cmd(Sec, {"cylinder": {"face": BossCyl}}, offset_mm=18, decimals=2)),
        ("sec_bore6", dim_cmd(Sec, {"cylinder": {"face": BoreCyl}}, offset_mm=8, decimals=2)),
        ("m4_size", dim_cmd(Top, {"radial": {"edge": [73.65, 52, 14]}}, override_text=" ", text_to_mm=[202, 242], decimals=2)),
        ("m5_b_dim", dim_cmd(Top, {"radial": {"edge": [-61.25, -68, 8]}}, override_text="Ø5.5", text_to_mm=[22, 154], decimals=2)),
        ("m5_c_dim", dim_cmd(Top, {"radial": {"edge": [66.75, -68, 8]}}, override_text="Ø5.5", text_to_mm=[205, 154], decimals=2)),
        ("m5_pat_dim", dim_cmd(Top, {"radial": {"edge": [66.75, 68, 8]}}, override_text=" ", text_to_mm=[202, 269], decimals=2)),
    ]
    dim_results = sb.run([cmd for _, cmd in dim_specs], "dimensions")
    for (key, _), res in zip(dim_specs, dim_results):
        sb.ids[key] = res["dimension"]

    gdt_stage = sb.run(
        [
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": Top,
                    "letters": "A",
                    "controls": {"face": {"face": Btop, "end": [-52, 40]}},
                    "at": [-88, 67],
                },
            },
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": Top,
                    "letters": "B",
                    "controls": {"dimension": sb.ids["m5_b_dim"]},
                    "at": [-90, -61],
                },
            },
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": Top,
                    "letters": "C",
                    "controls": {"dimension": sb.ids["m5_c_dim"]},
                    "at": [93, -61],
                },
            },
        ],
        "gdt_datums",
    )
    sb.ids["datum_A"] = gdt_stage[0]["datum"]
    sb.ids["datum_B"] = gdt_stage[1]["datum"]
    sb.ids["datum_C"] = gdt_stage[2]["datum"]

    gdt_frames = sb.run(
        [
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "flatness",
                    "controls": {"face": {"face": Btop, "end": [-54, 29]}},
                    "tolerance_mm": 0.025,
                    "at": [-96, 53],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "perpendicularity",
                    "controls": {"dimension": sb.ids["m5_b_dim"]},
                    "tolerance_mm": 0.05,
                    "diameter": True,
                    "datums": [{"letters": "A"}],
                    "at": [-96, -69.2],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["m5_c_dim"]},
                    "tolerance_mm": 0.05,
                    "diameter": True,
                    "datums": [{"letters": "A"}, {"letters": "B"}],
                    "at": [76, -69.2],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["m4_size"]},
                    "tolerance_mm": 0.20,
                    "diameter": True,
                    "material": "maximum",
                    "datums": [{"letters": "A"}, {"letters": "B"}, {"letters": "C"}],
                    "at": [92, 20],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["m5_pat_dim"]},
                    "tolerance_mm": 0.25,
                    "diameter": True,
                    "material": "maximum",
                    "datums": [{"letters": "A"}, {"letters": "B"}, {"letters": "C"}],
                    "at": [92, 47],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "surface_profile",
                    "controls": {"face": {"face": {"body": "coldplate_base", "index": 364}, "end": [36, -3.75]}},
                    "tolerance_mm": 0.05,
                    "datums": [{"letters": "A"}],
                    "at": [116, -33],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Sec,
                    "characteristic": "parallelism",
                    "controls": {"face": {"face": B0, "end": [40, -7]}},
                    "tolerance_mm": 0.05,
                    "datums": [{"letters": "A"}],
                    "at": [105, -18],
                },
            },
        ],
        "gdt_frames",
    )
    for idx, item in enumerate(gdt_frames):
        sb.ids[f"gdt_frame_{idx}"] = item.get("frame")

    notes_text = (
        "MANUFACTURING NOTES:\n"
        "1. GENERAL TOLERANCES: ISO 2768-mK.\n"
        "2. SURFACE FINISH: Ra 0.8 um ON DATUM A SEALING FACE AND O-RING GLAND FLOOR/WALLS;\n"
        "   Ra 3.2 um ALL OTHER MACHINED SURFACES.\n"
        "3. R1.5 MAX INTERNAL FLOOR-TO-WALL CUTTER FILLETS PERMITTED INSIDE FLUID CAVITY.\n"
        "4. DEBURR ALL PORT INTERSECTIONS CLEANLY.\n"
        "5. CHROMATE CONVERSION COAT PER MIL-DTL-5541 TYPE II CLASS 3 FOR ELECTRICAL/THERMAL\n"
        "   CONDUCTIVITY AND CORROSION PROTECTION.\n"
        "6. INTERPRET DIMENSIONS AND TOLERANCES PER ASME Y14.5-2018. ALL DIMENSIONS IN MM.\n"
        "7. ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018.\n"
        "8. 4X R8.0 PLATE CORNERS."
    )
    sb.run(
        [
            {"command": "drawing.image.add", "params": {"file": str(crop_path), "rect_mm": [300, 125, 381, 173], "sheet": sb.sheet_id}},
            note({"sheet": sb.sheet_id}, [16, 42], notes_text, cap=2.1, align="left"),
            note({"sheet": sb.sheet_id}, [112, 279.5], "TOP VIEW  (SCALE 0.75:1)", cap=2.2, align="center"),
            note({"sheet": sb.sheet_id}, [240, 190], "PIN-FIN GRID: 98X Ø4.0 PINS, X = -48.0 TO +48.0\n8.0 X-PITCH, 10.0 Y-PITCH, 5.0 STAGGER, 11.0 HEADERS", cap=1.85, align="left"),
            note({"sheet": sb.sheet_id}, [228, 180.4], "98X", cap=1.9, align="left"),
            note({"sheet": sb.sheet_id}, [195, 128], "CAVITY POCKET 122.0 x 82.0, 4X R2.5 CORNERS\n11.0 DEEP FROM Z = 14.0, 3.0 FLOOR", cap=1.85, align="left"),
            note({"sheet": sb.sheet_id}, [204, 269], "2X Ø5.5 THRU (REMAINING 2 LUGS,\n4X TOTAL ON [128.0] x [136.0] BASIC\nPATTERN, R8.0 TIPS, R2.0 ROOT BLENDS)", cap=1.85, align="left"),
            note({"sheet": sb.sheet_id}, [204, 242], "12X M4 X 0.7 - 6H X 9.0 DP\n(Ø3.3 TAP DRILL) ON [144.0] x\n[104.0] BASIC PATTERN, [36.0] PITCH", cap=1.85, align="left"),
            note({"sheet": sb.sheet_id}, [345, 276], "ISOMETRIC REFERENCE", cap=2.3, align="center"),
            note({"sheet": sb.sheet_id}, [345, 270.5], "SCALE 0.5:1", cap=2.1, align="center"),
            note({"sheet": sb.sheet_id}, [340.5, 117], "DETAIL C  (SCALE 3:1)", cap=2.4, align="center"),
            note({"sheet": sb.sheet_id}, [175, 122], "PORT BORE CL: Y = +/-35.0, Z = 7.25 FROM Z = 0", cap=2.0, align="left"),
            note({"sheet": sb.sheet_id}, [175, 116], "LUG THICKNESS 8.0 (4X)", cap=2.0, align="left"),
        ],
        "notes_and_image",
    )

    # Attached leader notes on the base top view.
    leader_notes = [
        (
            {"edge": {"view": Top, "edge": [66.7, 20, 14]}},
            [128, -1],
            "O-RING GLAND CENTERLINE 131.0 x 91.0\n4X R6.0; 2.40 WIDE x 1.35 DEEP,\nR0.4 ROOT FILLETS",
            1.85,
        ),
    ]
    leader_cmds = []
    for anchor, at, content, cap in leader_notes:
        leader_cmds.append(
            {
                "command": "drawing.note.add",
                "params": {"anchor": anchor, "at": at, "content": content, "cap_mm": cap, "align": "left"},
            }
        )
    sb.run(leader_cmds, "leader_notes")

    # Vector overlay: Detail C dimensions and the C callout box on Section B-B.
    def arrow_line(a: list[float], b: list[float], head: float = 1.9, style: str = "thin") -> list[dict[str, Any]]:
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / length, dy / length
        px, py = -uy, ux
        tip1 = [b[0] - ux * head + px * head * 0.55, b[1] - uy * head + py * head * 0.55]
        tip2 = [b[0] - ux * head - px * head * 0.55, b[1] - uy * head - py * head * 0.55]
        return [
            line_stroke(a, b, style),
            line_stroke(tip1, b, style),
            line_stroke(tip2, b, style),
        ]

    overlay: list[dict[str, Any]] = []
    # Circular DETAIL C callout boundary on Section B-B around the left inlet wall and O-ring gland.
    overlay.append({
        "stroke": {
            "path": [
                {"type": "arc", "center": [71.5, 100.0], "radius": 17.0, "start": 0, "sweep": 3.141592653589793},
                {"type": "arc", "center": [71.5, 100.0], "radius": 17.0, "start": 3.141592653589793, "sweep": 3.141592653589793},
            ],
            "line": "thin",
        }
    })
    overlay.append(text_piece([90.0, 112.0], "DETAIL C", cap=2.0, align="left"))
    # Detail C title block on the left of the enlarged section.
    overlay.append(text_piece([236, 166], "O-RING GLAND:", cap=2.2, align="left"))
    overlay.append(text_piece([236, 162], "WIDTH 2.40 +0.10/-0.00", cap=2.0, align="left"))
    overlay.append(text_piece([236, 158], "DEPTH 1.35 +0.05/-0.00", cap=2.0, align="left"))
    overlay.append(text_piece([236, 154], "R0.4 ROOT FILLETS (BOTH ROOTS)", cap=2.0, align="left"))
    overlay.extend(arrow_line([286, 162], [345.9, 168.2], 1.8, "thin"))
    overlay.append(text_piece([236, 118], "0.6 x 45° OUTER", cap=2.0, align="left"))
    overlay.append(text_piece([236, 114], "EDGE CHAMFER", cap=2.0, align="left"))
    overlay.extend(arrow_line([266, 116.0], [306.8, 128.6], 1.8, "thin"))
    # 2.40 wall clearance between groove floor and bore top wall.
    overlay.append(line_stroke([353.1, 165.95], [393, 165.95], "thin"))
    overlay.append(line_stroke([363, 158.75], [393, 158.75], "thin"))
    overlay.append(line_stroke([388, 158.75], [388, 165.95], "thin"))
    overlay.extend(arrow_line([388, 161.5], [388, 158.75], 1.7, "thin"))
    overlay.extend(arrow_line([388, 161.5], [388, 165.95], 1.7, "thin"))
    overlay.append(text_piece([391, 163.5], "2.40", cap=2.0, align="left"))
    overlay.append(text_piece([391, 160.3], "WALL CLR", cap=2.0, align="left"))
    # Image border to frame Detail C.
    overlay.append({
        "stroke": {
            "path": [
                {"type": "line", "a": [300, 125], "b": [381, 125]},
                {"type": "line", "a": [381, 125], "b": [381, 173]},
                {"type": "line", "a": [381, 173], "b": [300, 173]},
                {"type": "line", "a": [300, 173], "b": [300, 125]},
            ],
            "line": "thin",
        }
    })
    place_sheet_symbol(sb, "DETAIL_C_ANNOT", overlay, "detail_c_annot")

    preview = sb.sheet_root / "preview_base.png"
    sb.run(
        [
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(preview),
                    "dpi": 150,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            }
        ],
        "preview_export",
    )
    finalize_sheet(sb, "CP-101-001_revB2")
    print(f"Sheet 2 preview: {preview}")
    print("IDs:", json.dumps(sb.ids, indent=2))


def build_sheet3() -> None:
    sb = SheetBuilder("sheet3", "CP-101-002", "cp_101_002")
    title_overrides = {
        "title": "COLDPLATE LID",
        "identification_number": "CP-101-002",
        "created_by": "Ajeet Krishnasamy",
        "approved_by": "N/A",
        "date_of_issue": DATE,
        "sheet": "3/3",
        "material": "6061-T6 ALUMINUM",
        "finish": "SEE NOTES",
        "mass": "221.940 g",
        "legal_owner": "Ajeet Krishnasamy",
        "general_tolerances": "ISO 2768-mK",
        "scale": "0.75:1",
        "document_type": "PART DRAWING",
        "document_status": "FOR MFG",
        "department": "MECHANICAL ENG",
        "revision": "Rev B2",
    }
    lid_only_hide = [{"body": "coldplate_base"}, {"body": "oring_seal"}, {"body": "fluid_domain"}]
    res = sb.run(
        [
            {
                "command": "drawing.create",
                "params": {
                    "name": sb.drawing_name,
                    "template": "iso-a3-part",
                    "first_sheet_paper": {"size": {"standard": "a3"}, "orientation": "landscape", "dpi": 300},
                    "projection": "third",
                    "units": "mm",
                },
            },
            {"command": "drawing.gdt.standard", "params": {"standard": "asme"}},
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": "Sheet 1",
                    "view": "top",
                    "scale": "0.75:1",
                    "position_mm": [118, 200],
                    "hide_bodies": lid_only_hide,
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            },
        ],
        "views_top",
        open_drawing=False,
    )
    drawing = res[0]
    sb.sheet_id = drawing["sheets"][0]["id"]
    top_id = res[2]["view"]
    sb.ids["sheet3"] = sb.sheet_id
    sb.ids["top"] = top_id
    res = sb.run(
        [
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": sb.sheet_id,
                    "view": "iso_front_right",
                    "scale": "0.5:1",
                    "position_mm": [338, 236],
                    "hide_bodies": lid_only_hide,
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            },
            {
                "command": "drawing.view.section",
                "params": {
                    "parent": top_id,
                    "line": {"kind": "full", "points": [[-85, 21], [85, 21]], "arrows": "left"},
                    "place": {"at": [135, 100]},
                },
            },
            {
                "command": "drawing.sheet.set",
                "params": {"sheet": sb.sheet_id, "title_block_overrides": title_overrides},
            },
        ],
        "views_iso_section",
    )
    iso_id = res[0]["view"]
    section_id = res[1]["view"]
    sb.ids["iso"] = iso_id
    sb.ids["section"] = section_id
    sb.run(
        [{
            "command": "drawing.view.edit",
            "params": {"view": section_id, "set": {"scale": "1.5:1", "place": {"at": [135, 100]}, "label": {"letter": "D"}}},
        }],
        "section_scale",
    )

    def dim_cmd(view_id: str, kind: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
        params: dict[str, Any] = {"view": view_id, "kind": kind}
        params.update(kwargs)
        return {"command": "drawing.dimension.add", "params": params}

    Top = top_id
    Sec = section_id
    LidBottom = {"body": "coldplate_lid", "index": 52}
    LidTop = {"body": "coldplate_lid", "index": 0}
    Pad1Top = {"body": "coldplate_lid", "index": 42}
    Pad2Top = {"body": "coldplate_lid", "index": 17}

    dim_specs: list[tuple[str, dict[str, Any]]] = [
        ("lid_160", dim_cmd(Top, {"overall": {"body": "coldplate_lid", "direction": "horizontal"}}, line_through_mm=[118, 258], decimals=1)),
        ("lid_120", dim_cmd(Top, {"overall": {"body": "coldplate_lid", "direction": "vertical"}}, line_through_mm=[36, 200], decimals=1)),
        ("m4_size", dim_cmd(Top, {"radial": {"edge": [74.25, 52, 18]}}, override_text=" ", text_to_mm=[202, 252], decimals=2)),
        ("m3_size", dim_cmd(Top, {"radial": {"edge": [47.25, 21, 19.5]}}, override_text=" ", text_to_mm=[204, 219], decimals=2)),
        ("sec_lid4", dim_cmd(Sec, {"faces": {"a": LidBottom, "b": LidTop, "direction": "vertical"}}, line_through_mm=[270, 100], decimals=1)),
        ("sec_total5p5", dim_cmd(Sec, {"faces": {"a": LidBottom, "b": Pad1Top, "direction": "vertical"}}, line_through_mm=[288, 100], decimals=1)),
    ]
    dim_results = sb.run([cmd for _, cmd in dim_specs], "dimensions")
    for (key, _), res in zip(dim_specs, dim_results):
        sb.ids[key] = res["dimension"]

    gdt_datums = sb.run(
        [
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": Sec,
                    "letters": "A",
                    "controls": {"face": {"face": LidBottom, "end": [-40, -4]}},
                    "at": [-116, -14],
                },
            },
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": Top,
                    "letters": "B",
                    "controls": {"face": {"face": {"body": "coldplate_lid", "index": 70}, "end": [-60, 0]}},
                    "at": [-69, -5],
                },
            },
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": Top,
                    "letters": "C",
                    "controls": {"face": {"face": {"body": "coldplate_lid", "index": 64}, "end": [-36, -45]}},
                    "at": [-36, -56],
                },
            },
        ],
        "gdt_datums",
    )
    sb.ids["datum_A"] = gdt_datums[0]["datum"]
    sb.ids["datum_B"] = gdt_datums[1]["datum"]
    sb.ids["datum_C"] = gdt_datums[2]["datum"]

    gdt_frames = sb.run(
        [
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Sec,
                    "characteristic": "flatness",
                    "controls": {"face": {"face": LidBottom, "end": [-40, -4]}},
                    "tolerance_mm": 0.020,
                    "at": [-98, -14],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "perpendicularity",
                    "controls": {"face": {"face": {"body": "coldplate_lid", "index": 70}, "end": [-60, -25]}},
                    "tolerance_mm": 0.05,
                    "datums": [{"letters": "A"}],
                    "at": [-98, -57],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "perpendicularity",
                    "controls": {"face": {"face": {"body": "coldplate_lid", "index": 64}, "end": [-55, -45]}},
                    "tolerance_mm": 0.05,
                    "datums": [{"letters": "A"}],
                    "at": [-68, -57],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "flatness",
                    "controls": {"face": {"face": Pad1Top, "end": [-33, -12]}},
                    "tolerance_mm": 0.015,
                    "at": [-28, -57],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "parallelism",
                    "controls": {"face": {"face": Pad1Top, "end": [-10, -12]}},
                    "tolerance_mm": 0.025,
                    "datums": [{"letters": "A"}],
                    "at": [0, -57],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "flatness",
                    "controls": {"face": {"face": Pad2Top, "end": [20, -12]}},
                    "tolerance_mm": 0.015,
                    "at": [34, -57],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "parallelism",
                    "controls": {"face": {"face": Pad2Top, "end": [33, -12]}},
                    "tolerance_mm": 0.025,
                    "datums": [{"letters": "A"}],
                    "at": [62, -57],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["m4_size"]},
                    "tolerance_mm": 0.25,
                    "diameter": True,
                    "material": "maximum",
                    "datums": [{"letters": "A"}, {"letters": "B"}, {"letters": "C"}],
                    "at": [86, 42],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": Top,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["m3_size"]},
                    "tolerance_mm": 0.15,
                    "diameter": True,
                    "material": "maximum",
                    "datums": [{"letters": "A"}, {"letters": "B"}, {"letters": "C"}],
                    "at": [88, 5],
                },
            },
        ],
        "gdt_frames",
    )
    for idx, item in enumerate(gdt_frames):
        sb.ids[f"gdt_frame_{idx}"] = item.get("frame")

    notes_text = (
        "MANUFACTURING NOTES:\n"
        "1. GENERAL TOLERANCES: ISO 2768-mK.\n"
        "2. SURFACE FINISH: Ra 0.8 um ON DATUM A UNDERSIDE (O-RING SEALING FACE)\n"
        "   AND PAD 1 / PAD 2 TOP SURFACES; Ra 3.2 um ELSEWHERE.\n"
        "3. BREAK SHARP OUTER EDGES 0.3 mm MAX; KEEP DATUM A PERIMETER SEALING EDGE SHARP.\n"
        "4. CHROMATE CONVERSION COAT PER MIL-DTL-5541 TYPE II CLASS 3\n"
        "   (OR BARE MASKED THERMAL PADS FOR TIM INTERFACE).\n"
        "5. INTERPRET DIMENSIONS AND TOLERANCES PER ASME Y14.5-2018. ALL DIMENSIONS IN MM.\n"
        "6. 0.6 x 45° CHAMFERS ON LID TOP OUTER RIM AND PAD TOP RIMS.\n"
        "7. ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018."
    )
    sb.run(
        [
            note({"sheet": sb.sheet_id}, [16, 42], notes_text, cap=2.1, align="left"),
            note({"sheet": sb.sheet_id}, [118, 273], "TOP VIEW  (SCALE 0.75:1)", cap=2.2, align="center"),
            note({"sheet": sb.sheet_id}, [338, 279], "ISOMETRIC REFERENCE", cap=2.3, align="center"),
            note({"sheet": sb.sheet_id}, [338, 274], "SCALE 0.5:1", cap=2.1, align="center"),
            note({"sheet": sb.sheet_id}, [190, 265], "4X R8.0 CORNERS", cap=1.9, align="left"),
            note({"sheet": sb.sheet_id}, [204, 252], "12X Ø4.5 THRU", cap=1.85, align="left"),
            note({"sheet": sb.sheet_id}, [206, 219], "8X M3 X 0.5 - 6H X 3.5 DP\n(Ø2.5 TAP DRILL)", cap=1.85, align="left"),
            note({"sheet": sb.sheet_id}, [205, 196], "PAD 1: 4X ON 42.0 x 42.0 PATTERN\nPAD 2: 4X ON 24.0 x 42.0 PATTERN\n2.0 MIN SOLID WALL TO COOLANT", cap=1.85, align="left"),
        ],
        "notes",
    )

    leader_notes = [
        (
            {"edge": {"view": Top, "edge": [74.25, 52, 18]}},
            [87, 33],
            "ON 144.0 x 104.0 PATTERN,\n36.0 PITCH ON LONG SIDES",
            1.85,
        ),
        (
            {"edge": {"view": Top, "edge": [-26, 25.4, 19.5]}},
            [-19.5, 0],
            "PAD 1: 52.0 x 52.0, 4X R3.0\nCENTER X = -26.0, Y = 0.0",
            1.65,
        ),
        (
            {"edge": {"view": Top, "edge": [34, 25.4, 19.5]}},
            [25.5, 0],
            "PAD 2: 34.0 x 52.0\n4X R3.0\nCENTER X = +34.0",
            1.62,
        ),
    ]
    leader_cmds = []
    for anchor, at, content, cap in leader_notes:
        leader_cmds.append(
            {
                "command": "drawing.note.add",
                "params": {"anchor": anchor, "at": at, "content": content, "cap_mm": cap, "align": "center" if anchor["edge"]["edge"] in ([-26, 25.4, 19.5], [34, 25.4, 19.5]) else "left"},
            }
        )
    sb.run(leader_cmds, "leader_notes")

    preview = sb.sheet_root / "preview_lid.png"
    sb.run(
        [{
            "command": "drawing.export",
            "params": {
                "sheet": sb.sheet_id,
                "format": "png",
                "path": str(preview),
                "dpi": 150,
                "colour": "grey",
                "paper": "white",
                "stamp": False,
            },
        }],
        "preview_export",
    )
    finalize_sheet(sb, "CP-101-002_revB2")
    print(f"Sheet 3 preview: {preview}")
    print("IDs:", json.dumps(sb.ids, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sheet", choices=["1", "2", "3", "all"], default="1")
    args = parser.parse_args()
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    if args.sheet in ("1", "all"):
        build_sheet1()
    if args.sheet in ("2", "all"):
        build_sheet2()
    if args.sheet in ("3", "all"):
        build_sheet3()
    if args.sheet == "all":
        combine_pdfs()


if __name__ == "__main__":
    main()
