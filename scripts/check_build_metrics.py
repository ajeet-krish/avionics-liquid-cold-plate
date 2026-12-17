#!/usr/bin/env python3
"""Check that a script rebuild reproduces the locked Rev B master and variants."""

import json
import math
import sys
from pathlib import Path

EXPECTED = {
    "master": {
        "coldplate_base": 164162.33639523434,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
    },
    "v1_serpentine": {
        "coldplate_base": 178918.0089528028,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
        "fluid_domain": 97321.6126446567,
    },
    "v2_parallel": {
        "coldplate_base": 187774.4691063188,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
        "fluid_domain": 88465.1524911407,
    },
    "v3_pinfin": {
        "coldplate_base": 177708.88391751357,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
        "fluid_domain": 98530.7376799464,
    },
}

# Analytic fluid volumes for Rev B: R2.5 cavity plus two full cylindrical
# port stalks from the planar side wall to X = +/-98, minus the active core.
CAVITY_VOLUME = (122.0 * 82.0 - (4.0 - math.pi) * 2.5**2) * 11.0
PORT_STALK_VOLUME = 2.0 * math.pi * 3.0**2 * 37.0
CORE_VOLUME = {
    "v1_serpentine": 6.0 * ((111.0 * 2.0 + math.pi / 2.0) * 11.0),
    "v2_parallel": 11.0 * ((96.0 * 2.0 + math.pi) * 11.0),
    "v3_pinfin": 98.0 * math.pi * 2.0**2 * 11.0,
}
FLUID_ANALYTIC = {
    name: CAVITY_VOLUME + PORT_STALK_VOLUME - core for name, core in CORE_VOLUME.items()
}

TOL_MM3 = 0.02
SUM_SPREAD_LIMIT_MM3 = 10.0  # 0.01 cm^3
EXPECTED_BBOX = {
    "min": [-98.0001, -76.0001, -0.0001],
    "max": [98.0001, 76.0001, 19.5001],
}


def main(build: Path) -> int:
    failures = []
    measured = {}
    for name, expected_bodies in EXPECTED.items():
        path = build / f"{name}_eval.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        bodies = {b["name"]: b for b in data["bodies"]}
        measured[name] = bodies
        if data["body_count"] != len(expected_bodies):
            failures.append(
                f"{name}: body_count {data['body_count']} != {len(expected_bodies)}"
            )
        if set(bodies) != set(expected_bodies):
            failures.append(
                f"{name}: bodies {sorted(bodies)} != {sorted(expected_bodies)}"
            )
        for body_name, expected_volume in expected_bodies.items():
            body = bodies.get(body_name)
            if body is None:
                continue
            if not body["closed"]:
                failures.append(f"{name}.{body_name}: not closed")
            delta = abs(body["volume_mm3"] - expected_volume)
            if delta > TOL_MM3:
                failures.append(
                    f"{name}.{body_name}: volume {body['volume_mm3']:.6f} != {expected_volume:.6f}"
                )
        if name in FLUID_ANALYTIC:
            fluid = bodies.get("fluid_domain")
            if fluid is not None:
                delta = abs(fluid["volume_mm3"] - FLUID_ANALYTIC[name])
                if delta > TOL_MM3:
                    failures.append(
                        f"{name}.fluid_domain: analytic delta {delta:.6f} mm^3 exceeds {TOL_MM3}"
                    )
        timeline_issues = [
            (t["name"], t.get("error") or t.get("warning"))
            for t in data.get("timeline", [])
            if t.get("error") or t.get("warning")
        ]
        if timeline_issues:
            failures.append(f"{name}: timeline issues {timeline_issues}")
        if bodies:
            overall_min = [
                min(b["bbox"]["min"][i] for b in bodies.values()) for i in range(3)
            ]
            overall_max = [
                max(b["bbox"]["max"][i] for b in bodies.values()) for i in range(3)
            ]
            for got, want in zip(overall_min, EXPECTED_BBOX["min"]):
                if abs(got - want) > 0.05:
                    failures.append(
                        f"{name}: overall bbox min {got:.4f} differs from {want:.4f}"
                    )
            for got, want in zip(overall_max, EXPECTED_BBOX["max"]):
                if abs(got - want) > 0.05:
                    failures.append(
                        f"{name}: overall bbox max {got:.4f} differs from {want:.4f}"
                    )

    variant_sums = {}
    for name in ("v1_serpentine", "v2_parallel", "v3_pinfin"):
        bodies = measured.get(name, {})
        base = bodies.get("coldplate_base")
        fluid = bodies.get("fluid_domain")
        if base and fluid:
            variant_sums[name] = base["volume_mm3"] + fluid["volume_mm3"]
    if len(variant_sums) == 3:
        spread = max(variant_sums.values()) - min(variant_sums.values())
        if spread > SUM_SPREAD_LIMIT_MM3:
            failures.append(
                f"base+fluid sum spread {spread / 1000.0:.6f} cm^3 exceeds 0.01 cm^3"
            )

    if failures:
        print("REBUILD CHECK: FAIL")
        for failure in failures:
            print("  -", failure)
        return 1

    print("REBUILD CHECK: PASS")
    for name, expected_bodies in EXPECTED.items():
        print(f"  {name}: {len(expected_bodies)} bodies, volumes match, all closed")
    for name, total in variant_sums.items():
        print(f"  {name}: base + fluid = {total / 1000.0:.6f} cm^3")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: check_build_metrics.py <build_dir>")
        raise SystemExit(2)
    raise SystemExit(main(Path(sys.argv[1])))
