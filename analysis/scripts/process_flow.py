#!/usr/bin/env python3
"""Post-process AK-Vortex 3D LBM snapshots into hydraulic metrics and slices."""

import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RHO = 1065.0
MU = 3.7e-3
D_INLET = 0.006
A_GEOM = math.pi * D_INLET * D_INLET / 4.0
CASES = {
    "v1_serpentine": [0.02, 0.04, 0.06, 0.08],
    "v2_parallel": [0.02, 0.04, 0.06, 0.08],
    "v3_pinfin": [0.02, 0.04, 0.06, 0.08],
}


def read_snapshot(path):
    b = Path(path).read_bytes()
    assert b[:4] == b"V3D1", path
    nx, ny, nz = struct.unpack("<3I", b[4:16])
    step = struct.unpack("<Q", b[16:24])[0]
    n = nx * ny * nz
    off = 24
    arr = {}
    for name in ["u", "v", "w", "speed", "rho", "pressure"]:
        arr[name] = np.frombuffer(b, dtype="<f4", count=n, offset=off).reshape(
            nz, ny, nx
        )
        off += n * 4
    solid = np.frombuffer(b, dtype="u1", count=n, offset=off).reshape(nz, ny, nx)
    return nx, ny, nz, step, arr, solid


def plane6_cumulants(x):
    # sixth-order cumulant not needed; placeholder for stats
    return float(np.mean(x)), float(np.std(x))


def channel_indices(nx, ny, nz):
    # V2 channel geometry (global y mm, center -38.5..+38.5 step 7, band +-2.5 mm)
    return [(-38.5 + 7 * k) * 1e-3 for k in range(12)]


def process_case(variant, mdot):
    tag = f"{variant}_m{int(round(mdot * 1000)):03d}"
    run_dir = ROOT / "analysis" / "work" / "flow" / tag
    snap_path = run_dir / "snapshot_avg_3d.bin"
    if not snap_path.exists():
        snap_path = run_dir / "snapshot_3d.bin"
    if not snap_path.exists():
        raise FileNotFoundError(snap_path)
    nx, ny, nz, step, arr, solid = read_snapshot(snap_path)
    lx0, ly0, lz0 = 0.196, 0.082, 0.011
    dx, dy, dz = lx0 / nx, ly0 / ny, lz0 / nz
    origin = np.array([-lx0 / 2.0, -ly0 / 2.0, 0.003])
    fluid = solid == 0
    # inlet and outlet cells
    inlet = fluid[:, :, 0]
    outlet = fluid[:, :, -1]
    n_in = int(inlet.sum())
    n_out = int(outlet.sum())
    u_in_lu_sum = float(arr["u"][:, :, 0][inlet].sum())
    u_out_lu_sum = float(arr["u"][:, :, -1][outlet].sum())
    u_in_lu_mean = u_in_lu_sum / max(n_in, 1)
    u_out_lu_mean = u_out_lu_sum / max(n_out, 1)
    # physical velocity scale from voxel inlet area and target mass flow
    A_inlet_vox = n_in * dy * dz
    u_in_phys = mdot / (RHO * A_inlet_vox)
    U_scale = u_in_phys / max(u_in_lu_mean, 1e-12)
    Q_vol = mdot / RHO
    # mass balance on lattice planes
    mass_bal_pct = (u_out_lu_sum - u_in_lu_sum) / max(abs(u_in_lu_sum), 1e-12) * 100.0
    rho_u_in = float((arr["rho"][:, :, 0] * arr["u"][:, :, 0])[inlet].sum())
    rho_u_out = float((arr["rho"][:, :, -1] * arr["u"][:, :, -1])[outlet].sum())
    mass_bal_rho_pct = (rho_u_out - rho_u_in) / max(abs(rho_u_in), 1e-12) * 100.0
    # pressure drop on area-averaged planes (lattice pressure -> Pa)
    p_in_lu = float(arr["pressure"][:, :, 0][inlet].mean())
    p_out_lu = float(arr["pressure"][:, :, -1][outlet].mean())
    dp_lu = p_in_lu - p_out_lu
    dp_pa = RHO * U_scale * U_scale * dp_lu
    p_scale = RHO * U_scale * U_scale
    p_pump_w = Q_vol * dp_pa
    # Reynolds numbers
    Re_inlet = RHO * u_in_phys * D_INLET / MU
    # core reference velocities from geometry
    if variant == "v1_serpentine":
        A_core = 0.010 * 0.011  # series passes: full flow passes each 10 x 11 mm pass
        Dh_core = 4 * (0.010 * 0.011) / (2 * (0.010 + 0.011))
    elif variant == "v2_parallel":
        A_core = 12 * (0.005 * 0.011)
        Dh_core = 4 * (0.005 * 0.011) / (2 * (0.005 + 0.011))
    else:
        A_core = 0.122 * 0.082 - 98 * math.pi * 0.002**2
        Dh_core = 0.00543  # minimum pin gap
    v_core = Q_vol / A_core
    Re_core = RHO * v_core * Dh_core / MU
    # Core pressure drop between channel-bank planes (excludes inlet/outlet port losses)
    if variant == "v2_parallel":
        x_core_lo_mm, x_core_hi_mm = -49.0, 49.0
    elif variant == "v1_serpentine":
        x_core_lo_mm, x_core_hi_mm = -50.0, 50.0
    else:
        x_core_lo_mm, x_core_hi_mm = -49.0, 49.0
    def plane_at(x_mm):
        ix = int(round(((x_mm * 1e-3) - origin[0]) / dx - 0.5))
        ix = max(0, min(nx - 1, ix))
        m = fluid[:, :, ix]
        if m.sum() == 0:
            return None, None
        return ix, float(arr["pressure"][:, :, ix][m].mean())
    ix_lo, p_core_lo = plane_at(x_core_lo_mm)
    ix_hi, p_core_hi = plane_at(x_core_hi_mm)
    if p_core_lo is not None and p_core_hi is not None:
        dp_core_lu = p_core_lo - p_core_hi
        dp_core_pa = RHO * U_scale * U_scale * dp_core_lu
    else:
        dp_core_lu = float("nan"); dp_core_pa = float("nan")

    # Mid-plane z = 8.5 mm index
    z_mid = int(round((0.0085 - origin[2]) / dz - 0.5))
    z_mid = max(0, min(nz - 1, z_mid))
    x_coords = origin[0] + (np.arange(nx) + 0.5) * dx
    y_coords = origin[1] + (np.arange(ny) + 0.5) * dy
    z_mid_coord = float(origin[2] + (z_mid + 0.5) * dz)
    speed_mid = arr["speed"][z_mid] * U_scale
    p_mid_pa = arr["pressure"][z_mid] * p_scale
    fluid_mid = fluid[z_mid]

    extra = {}
    if variant == "v2_parallel":
        x_mid = int(round((0.0 - origin[0]) / dx - 0.5))
        centers = channel_indices(nx, ny, nz)
        y_centers = origin[1] + (np.arange(ny) + 0.5) * dy
        splits = []
        for c in centers:
            mask = fluid[:, :, x_mid] & (np.abs(y_centers[None, :] - c) <= 0.0025)
            q_i = float(arr["u"][:, :, x_mid][mask].sum()) * U_scale * dy * dz
            splits.append(q_i)
        total = sum(splits)
        pct = [100.0 * q / total for q in splits]
        mean_pct = 100.0 / 12.0
        extra["channel_centers_mm"] = [c * 1000 for c in centers]
        extra["channel_flow_pct"] = pct
        extra["channel_flow_m3_s"] = splits
        extra["maldistribution_max_dev_pct"] = max(abs(p - mean_pct) for p in pct)
        extra["maldistribution_max_min_ratio"] = max(pct) / min(pct)
        extra["maldistribution_std_pct"] = float(np.std(pct))
        extra["plane_mass_split_sum_m3_s"] = total
    if variant == "v1_serpentine":
        # U-turn windows around baffle tips
        baffles = [
            (-0.030, 0.050),
            (-0.018, -0.050),
            (-0.006, 0.050),
            (0.006, -0.050),
            (0.018, 0.050),
            (0.030, -0.050),
        ]
        v_pass = v_core
        V_ut = []
        stagn = []
        recirc = []
        for by, bx in baffles:
            xlo, xhi = (0.040, 0.061) if bx > 0 else (-0.061, -0.040)
            ylo, yhi = by - 0.011, by + 0.011
            xs = origin[0] + (np.arange(nx) + 0.5) * dx
            ys = origin[1] + (np.arange(ny) + 0.5) * dy
            zs = origin[2] + (np.arange(nz) + 0.5) * dz
            m = (
                fluid
                & ((xs >= xlo) & (xs <= xhi))[None, None, :]
                & ((ys >= ylo) & (ys <= yhi))[None, :, None]
                & ((zs >= 0.0032) & (zs <= 0.0138))[:, None, None]
            )
            ncell = int(m.sum())
            if ncell == 0:
                continue
            vol = ncell * dx * dy * dz
            V_ut.append(vol)
            sp = arr["speed"][m] * U_scale
            stagn.append(float(np.mean(sp < 0.10 * v_pass)))
            # expected x direction: approach pass for this baffle; lower half same as approach,
            # upper half opposite. Approach direction sign = sign(bx) (tip at +X means approach +X)
            ux = arr["u"][m]
            yy = np.broadcast_to(ys[None, :, None], fluid.shape)[m]
            # For baffle at by, flow approaches from the open side:
            # tip at +X: approach pass below (y<by) flows +X, upper pass flows -X.
            # tip at -X: approach pass above (y>by) flows -X, lower pass flows +X.
            expected = np.where(yy < by, np.sign(bx), -np.sign(bx))
            recirc.append(float(np.mean((ux * expected) < -0.05 * (v_pass / U_scale))))
        extra["uturn_volume_m3"] = float(sum(V_ut))
        extra["uturn_stagnation_fraction"] = float(np.mean(stagn)) if stagn else 0.0
        extra["uturn_recirculation_fraction"] = (
            float(np.mean(recirc)) if recirc else 0.0
        )
        extra["uturn_count"] = len(V_ut)
    if variant == "v3_pinfin":
        xs = origin[0] + (np.arange(nx) + 0.5) * dx
        ys = origin[1] + (np.arange(ny) + 0.5) * dy
        zs = origin[2] + (np.arange(nz) + 0.5) * dz
        # headers: x in [-61,-49] mm and [49,61] mm, cavity y +-41
        header_stats = {}
        v_header = Q_vol / (
            0.082 * 0.011
        )  # superficial velocity through one header cross-section
        for side, (xlo, xhi), main_sign in [
            ("inlet", (-0.061, -0.049), 1.0),
            ("outlet", (0.049, 0.061), -1.0),
        ]:
            m = (
                fluid
                & ((xs >= xlo) & (xs <= xhi))[None, None, :]
                & ((ys >= -0.041) & (ys <= 0.041))[None, :, None]
                & ((zs >= 0.0032) & (zs <= 0.0138))[:, None, None]
            )
            ncell = int(m.sum())
            sp = arr["speed"][m] * U_scale
            ux = arr["u"][m]
            header_stats[side] = {
                "cells": ncell,
                "volume_m3": ncell * dx * dy * dz,
                "stagnation_fraction": float(np.mean(sp < 0.05 * v_header)),
                "recirculation_fraction": float(
                    np.mean(ux * main_sign < -0.02 * (v_header / U_scale))
                ),
            }
        extra["headers"] = header_stats
        extra["header_superficial_velocity_m_s"] = v_header

    # Save midplane slices for contour plots (always, small)
    slices_dir = ROOT / "analysis" / "work" / "flow" / "slices"
    slices_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        slices_dir / f"slices_{tag}.npz",
        x=x_coords,
        y=y_coords,
        z_mid=z_mid_coord,
        speed_mid=speed_mid.astype(np.float32),
        pressure_mid_pa=p_mid_pa.astype(np.float32),
        fluid_mid=fluid_mid.astype(np.uint8),
        U_scale=U_scale,
    )

    res = {
        "variant": variant,
        "mass_flow_kg_s": mdot,
        "snapshot": str(snap_path),
        "steps": int(step),
        "grid": [int(nx), int(ny), int(nz)],
        "spacing_m": [dx, dy, dz],
        "velocity_scale_m_per_lu": U_scale,
        "u_inlet_phys_m_s": u_in_phys,
        "inlet_cells": n_in,
        "outlet_cells": n_out,
        "inlet_flux_lu_sum": u_in_lu_sum,
        "outlet_flux_lu_sum": u_out_lu_sum,
        "mass_balance_error_pct": mass_bal_pct,
        "mass_balance_rho_u_error_pct": mass_bal_rho_pct,
        "p_inlet_lu": p_in_lu,
        "p_outlet_lu": p_out_lu,
        "dp_lu": dp_lu,
        "dp_pa": dp_pa,
        "dp_kpa": dp_pa / 1000.0,
        "core_plane_x_m": [x_core_lo_mm * 1e-3, x_core_hi_mm * 1e-3],
        "dp_core_lu": dp_core_lu,
        "dp_core_pa": dp_core_pa,
        "dp_core_kpa": dp_core_pa / 1000.0,
        "pumping_power_w": p_pump_w,
        "volume_flow_m3_s": Q_vol,
        "Re_inlet": Re_inlet,
        "v_core_m_s": v_core,
        "Re_core": Re_core,
        "z_mid_m": z_mid_coord,
    }
    res.update(extra)
    out_dir = ROOT / "analysis" / "results" / "flow"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"flow_{tag}.json").write_text(json.dumps(res, indent=2) + "\n")
    print(
        f"{tag}: dp={dp_pa / 1000:.3f} kPa, P={p_pump_w:.4f} W, mass_err={mass_bal_pct:.2f}%, Re_in={Re_inlet:.0f}, Re_core={Re_core:.1f}"
    )
    return res


def main():
    args = sys.argv[1:]
    if args and args[0] == "--case":
        process_case(args[1], float(args[2]))
    else:
        for variant in CASES:
            for mdot in CASES[variant]:
                try:
                    process_case(variant, mdot)
                except FileNotFoundError as e:
                    print("missing", e)


if __name__ == "__main__":
    main()
