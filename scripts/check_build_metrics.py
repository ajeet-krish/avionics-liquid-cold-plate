#!/usr/bin/env python3
"""Check that a script rebuild reproduces the locked master and variants."""

import json
import sys
from pathlib import Path

EXPECTED = {
    "master": {
        "coldplate_base": 164332.69640478387,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
    },
    "v1_serpentine": {
        "coldplate_base": 179088.3689623524,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
        "fluid_domain": 97151.25263510706,
    },
    "v2_parallel": {
        "coldplate_base": 187944.82911586837,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
        "fluid_domain": 88294.79248159111,
    },
    "v3_pinfin": {
        "coldplate_base": 175667.56269893592,
        "coldplate_lid": 82200.02398458812,
        "oring_seal": 884.2639810131989,
        "fluid_domain": 100572.05889852392,
    },
}

TOL_MM3 = 0.02
EXPECTED_BBOX = {
    "min": [-98.0001, -76.0001, -0.0001],
    "max": [98.0001, 76.0001, 19.5001],
}


def main(build: Path) -> int:
    failures = []
    for name, expected_bodies in EXPECTED.items():
        path = build / f"{name}_eval.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        bodies = {b["name"]: b for b in data["bodies"]}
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
                    f"{name}.{body_name}: volume {body['volume_mm3']:.4f} != {expected_volume:.4f}"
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

    if failures:
        print("REBUILD CHECK: FAIL")
        for failure in failures:
            print("  -", failure)
        return 1

    print("REBUILD CHECK: PASS")
    for name, expected_bodies in EXPECTED.items():
        print(f"  {name}: {len(expected_bodies)} bodies, volumes match, all closed")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: check_build_metrics.py <build_dir>")
        raise SystemExit(2)
    raise SystemExit(main(Path(sys.argv[1])))
