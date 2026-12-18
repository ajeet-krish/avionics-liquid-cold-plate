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


def run_meta(run_dir):
    try:
        return json.loads((run_dir / "meta.json").read_text())
    except Exception:
        return None


def resolve_run_dir(tag):
    flow_dir = ROOT / "analysis" / "work" / "flow" / tag
    meta = run_meta(flow_dir)
    if meta and str(meta.get("solver", "")).startswith("steady"):
        return flow_dir
    for prefix in ["prod_", "long_", ""]:
        cand = ROOT / "analysis" / "work" / "steady" / f"{prefix}{tag}"
        if (cand / "snapshot_avg_3d.bin").exists() and (cand / "meta.json").exists():
            m = run_meta(cand)
            if m and str(m.get("solver", "")).startswith("steady"):
                return cand
    return flow_dir


def span_runs(active):
    runs = []
    in_run = False
    start = 0
    for j, flag in enumerate(active):
        if flag and not in_run:
            start = j
            in_run = True
        elif not flag and in_run:
            runs.append((start, j - 1))
            in_run = False
    if in_run:
        runs.append((start, len(active) - 1))
    return runs


def process_case(variant, mdot):
    tag = f"{variant}_m{int(round(mdot * 1000)):03d}"
    run_dir = resolve_run_dir(tag)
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
    steady_meta = None
    try:
        steady_meta = json.loads((run_dir / "meta.json").read_text())
    except Exception:
        steady_meta = None
    is_steady = bool(steady_meta and str(steady_meta.get("solver", "")).startswith("steady"))
    if is_steady:
        U_scale = 1.0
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
    v_port = Q_vol / A_GEOM
    k_eff_port = dp_pa / max(0.5 * RHO * v_port * v_port, 1e-30)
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
    Re_d_max = None
    Re_d_open = None
    if variant == "v3_pinfin":
        d_pin = 0.004
        A_min = (0.082 - 8 * d_pin) * 0.011
        A_open = 0.082 * 0.011
        Re_d_max = RHO * (Q_vol / A_min) * d_pin / MU
        Re_d_open = RHO * (Q_vol / A_open) * d_pin / MU
        Re_core = Re_d_max
    # Core total-pressure drop definitions (steady fields)
    # Physical coordinates of voxel centres
    ys = origin[1] + (np.arange(ny) + 0.5) * dy
    x_mid = int(round((0.0 - origin[0]) / dx - 0.5))
    x_mid = max(0, min(nx - 1, x_mid))
    active_y = fluid[:, :, x_mid].any(axis=0)
    mid_spans = span_runs(active_y)
    dy_mid = mid_spans

    def ix_at(x_m):
        ix = int(round((x_m - origin[0]) / dx - 0.5))
        return max(0, min(nx - 1, ix))

    def section_metrics(ix, j0, j1):
        if j1 < j0:
            return None
        m = fluid[:, j0 : j1 + 1, ix]
        if not m.any():
            return None
        uu = arr["u"][:, j0 : j1 + 1, ix][m].astype(float) * U_scale
        vv = arr["v"][:, j0 : j1 + 1, ix][m].astype(float) * U_scale
        ww = arr["w"][:, j0 : j1 + 1, ix][m].astype(float) * U_scale
        pp = arr["pressure"][:, j0 : j1 + 1, ix][m].astype(float) * p_scale
        pt = pp + 0.5 * RHO * (uu * uu + vv * vv + ww * ww)
        wgt = np.abs(uu)
        pt_mass = float((pt * wgt).sum() / max(float(wgt.sum()), 1e-30))
        p_mean = float(pp.mean())
        flux = float(uu.sum() * dy * dz)
        return pt_mass, p_mean, flux, int(m.sum())

    dp_core_total_pa = float("nan")
    dp_core_static_pa = float("nan")
    dp_core_method = ""
    dp_core_aux = {}
    mid_net_flux = float(arr["u"][:, :, x_mid][fluid[:, :, x_mid]].sum()) * U_scale * dy * dz
    mid_core_mass_balance_pct = (mid_net_flux - Q_vol) / max(Q_vol, 1e-30) * 100.0

    if variant == "v1_serpentine":
        if len(mid_spans) >= 7:
            j0, j1 = mid_spans[0]
            k0, k1 = mid_spans[-1]
            ix_in = ix_at(-0.0575)
            ix_out = ix_at(0.0575)
            min_m = section_metrics(ix_in, j0, j1)
            mout_m = section_metrics(ix_out, k0, k1)
            if min_m and mout_m:
                dp_core_total_pa = min_m[0] - mout_m[0]
                dp_core_static_pa = min_m[1] - mout_m[1]
                dp_core_aux = {
                    "core_in_ix": ix_in,
                    "core_out_ix": ix_out,
                    "core_in_pt_mass_pa": min_m[0],
                    "core_out_pt_mass_pa": mout_m[0],
                    "core_in_p_mean_pa": min_m[1],
                    "core_out_p_mean_pa": mout_m[1],
                    "core_in_flux_m3_s": min_m[2],
                    "core_out_flux_m3_s": mout_m[2],
                    "core_passes": len(mid_spans),
                }
        dp_core_method = "V1 pass 1 at x=-57.5 mm to pass 7 at x=+57.5 mm, mass-weighted total pressure"
    elif variant == "v2_parallel":
        ix_in = ix_at(-0.0485)
        ix_out = ix_at(0.0485)
        num_t = 0.0
        num_s = 0.0
        den = 0.0
        chan_rows = []
        for (j0, j1) in mid_spans:
            mmid = fluid[:, j0 : j1 + 1, x_mid]
            if not mmid.any():
                continue
            u_mid = arr["u"][:, j0 : j1 + 1, x_mid][mmid].astype(float) * U_scale
            q_i = float(u_mid.sum() * dy * dz)
            min_m = section_metrics(ix_in, j0, j1)
            mout_m = section_metrics(ix_out, j0, j1)
            if not min_m or not mout_m:
                continue
            num_t += q_i * (min_m[0] - mout_m[0])
            num_s += q_i * (min_m[1] - mout_m[1])
            den += abs(q_i)
            chan_rows.append(
                {
                    "y_lo_mm": float(ys[j0] * 1000.0),
                    "y_hi_mm": float(ys[j1] * 1000.0),
                    "q_m3_s": q_i,
                    "pt_in_pa": min_m[0],
                    "pt_out_pa": mout_m[0],
                    "p_in_pa": min_m[1],
                    "p_out_pa": mout_m[1],
                    "flux_in_m3_s": min_m[2],
                    "flux_out_m3_s": mout_m[2],
                }
            )
        if den > 0:
            dp_core_total_pa = num_t / den
            dp_core_static_pa = num_s / den
        dp_core_aux = {
            "core_in_ix": ix_in,
            "core_out_ix": ix_out,
            "core_channels": chan_rows,
        }
        dp_core_method = "V2 flow-weighted per-channel total pressure between x=-48.5 mm and x=+48.5 mm"
    else:
        ix_in = ix_at(-0.0485)
        ix_out = ix_at(0.0485)
        min_m = section_metrics(ix_in, 0, ny - 1)
        mout_m = section_metrics(ix_out, 0, ny - 1)
        if min_m and mout_m:
            dp_core_total_pa = min_m[0] - mout_m[0]
            dp_core_static_pa = min_m[1] - mout_m[1]
            dp_core_aux = {
                "core_in_ix": ix_in,
                "core_out_ix": ix_out,
                "core_in_pt_mass_pa": min_m[0],
                "core_out_pt_mass_pa": mout_m[0],
                "core_in_flux_m3_s": min_m[2],
                "core_out_flux_m3_s": mout_m[2],
            }
        dp_core_method = "V3 mass-weighted total pressure between x=-48.5 mm and x=+48.5 mm"

    dp_core_pa = dp_core_total_pa
    dp_core_kpa = dp_core_pa / 1000.0

    # Port centerline plane z = 7.25 mm (linear interpolation between adjacent z planes)
    z_target = 0.00725
    kf = (z_target - origin[2]) / dz - 0.5
    k0 = int(math.floor(kf))
    w1 = kf - k0
    k1 = k0 + 1
    k0 = max(0, min(nz - 1, k0)); k1 = max(0, min(nz - 1, k1))
    z_mid = k0
    x_coords = origin[0] + (np.arange(nx) + 0.5) * dx
    y_coords = origin[1] + (np.arange(ny) + 0.5) * dy
    z_mid_coord = float(z_target)
    fluid_mid = fluid[k0] & fluid[k1]
    speed_mid = ((1.0 - w1) * arr["speed"][k0] + w1 * arr["speed"][k1]) * U_scale
    p_mid_pa = ((1.0 - w1) * arr["pressure"][k0] + w1 * arr["pressure"][k1]) * p_scale
    p_out_pa = p_out_lu * p_scale
    p_mid_gauge_pa = p_mid_pa - p_out_pa

    extra = {}
    if variant == "v2_parallel":
        centers = channel_indices(nx, ny, nz)
        y_centers = origin[1] + (np.arange(ny) + 0.5) * dy
        splits = []
        for c in centers:
            mask = fluid[:, :, x_mid] & (np.abs(y_centers[None, :] - c) <= 0.0025)
            q_i = float(arr["u"][:, :, x_mid][mask].sum()) * U_scale * dy * dz
            splits.append(q_i)
        total = sum(splits)
        pct = [100.0 * q / Q_vol for q in splits]
        mean_pct = 100.0 / 12.0
        extra["channel_centers_mm"] = [c * 1000 for c in centers]
        extra["channel_flow_pct"] = pct
        extra["channel_flow_m3_s"] = splits
        extra["channel_flow_sum_m3_s"] = total
        extra["channel_flow_sum_pct_of_mdot"] = 100.0 * total / Q_vol
        extra["channel_reverse_count"] = int(sum(1 for q in splits if q < -1e-12))
        extra["maldistribution_max_dev_pct"] = max(abs(p - mean_pct) for p in pct)
        extra["maldistribution_max_min_ratio"] = max(pct) / min(pct)
        extra["maldistribution_std_pct"] = float(np.std(pct))
        extra["plane_mass_split_sum_m3_s"] = total
        extra["plane_mass_split_balance_pct"] = (total - Q_vol) / max(Q_vol, 1e-30) * 100.0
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
        pressure_mid_gauge_pa=p_mid_gauge_pa.astype(np.float32),
        p_outlet_pa=float(p_out_pa),
        p_inlet_pa=float(p_in_lu * p_scale),
        fluid_mid=fluid_mid.astype(np.uint8),
        U_scale=U_scale,
    )

    res = {
        "variant": variant,
        "mass_flow_kg_s": mdot,
        "snapshot": str(snap_path),
        "solver": (steady_meta or {}).get("solver", "LBM time-averaged"),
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
        "dp_core_total_pa": dp_core_total_pa,
        "dp_core_total_kpa": dp_core_total_pa / 1000.0,
        "dp_core_static_pa": dp_core_static_pa,
        "dp_core_pa": dp_core_pa,
        "dp_core_kpa": dp_core_kpa,
        "dp_core_method": dp_core_method,
        "dp_core_aux": dp_core_aux,
        "mid_core_plane_x_m": 0.0,
        "mid_core_plane_mass_balance_pct": mid_core_mass_balance_pct,
        "pumping_power_w": p_pump_w,
        "volume_flow_m3_s": Q_vol,
        "v_port_m_s": v_port,
        "K_eff": k_eff_port,
        "Re_inlet": Re_inlet,
        "v_core_m_s": v_core,
        "Re_core": Re_core,
        "Re_core_method": "pin-bank Re_d,max (d_pin=4mm, v_max through 50x11 mm)" if variant == "v3_pinfin" else "channel hydraulic diameter",
        "Re_d_max": Re_d_max,
        "Re_d_open": Re_d_open,
        "z_mid_m": z_mid_coord,
        "solver_converged": (steady_meta or {}).get("converged"),
        "rel_velocity_change": (steady_meta or {}).get("rel_velocity_change"),
        "mass_residual_rel": (steady_meta or {}).get("mass_residual_rel"),
        "avg_outer_count": (steady_meta or {}).get("avg_outer_count"),
        "dp_kpa_total": dp_pa / 1000.0,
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
