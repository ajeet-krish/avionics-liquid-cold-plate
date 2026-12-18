#!/usr/bin/env python3
"""Build comparison plots, sanity checks, and JSON summaries for the CT study."""

import json
import math
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import NullFormatter

ROOT = Path(__file__).resolve().parents[2]
RES_CFD = ROOT / "analysis" / "results" / "cfd"
RES_FLOW = ROOT / "analysis" / "results" / "flow"
RES_FEA = ROOT / "analysis" / "results" / "fea"
PLOTS = ROOT / "analysis" / "plots"
PLOTS.mkdir(parents=True, exist_ok=True)

VARIANTS = ["v1_serpentine", "v2_parallel", "v3_pinfin"]
VLABEL = {
    "v1_serpentine": "V1 Serpentine",
    "v2_parallel": "V2 Parallel",
    "v3_pinfin": "V3 Pin-Fin",
}
COLORS = {"v1_serpentine": "#1f77b4", "v2_parallel": "#2ca02c", "v3_pinfin": "#d62728"}
FLOWS = [0.02, 0.04, 0.06, 0.08]
RHO = 1065.0
MU = 3.7e-3
TIN = 25.0
QTOT = 200.0


def tag(v, m):
    return f"{v}_m{int(round(m * 1000)):03d}"


def load_sweep(v, m):
    p = RES_CFD / tag(v, m) / "sweep_results.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def pick_dry(sweep):
    for s in sweep:
        if (not s["bonded"]) and s["contact_conductance_w_m2k"] == 2000.0:
            return s
    return None


def pick_bonded(sweep):
    for s in sweep:
        if s["bonded"]:
            return s
    return None


def load_flow(v, m):
    p = RES_FLOW / f"flow_{tag(v, m)}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def fRe_rect(alpha):
    a = min(alpha, 1.0 / alpha)
    return 96.0 * (
        1.0 - 1.3553 * a + 1.9467 * a**2 - 1.7012 * a**3 + 0.9564 * a**4 - 0.2537 * a**5
    )


def gnielinski_f(Re):
    if Re < 2300:
        return None
    return (0.79 * math.log(max(Re, 1.0)) - 1.64) ** -2


def _v2_flowweighted_shah(fl):
    w, h = 0.005, 0.011
    A_ch = w * h
    Dh = 4 * A_ch / (2 * (w + h))
    L = 0.098
    Po = fRe_rect(min(w, h) / max(w, h))
    rows = fl.get("dp_core_aux", {}).get("core_channels", [])
    num = 0.0
    den = 0.0
    top2 = 0.0
    total_abs = 0.0
    for r in rows:
        q = abs(r["q_m3_s"])
        if q <= 1e-15:
            continue
        v = q / A_ch
        Re = RHO * v * Dh / MU
        f = Po / max(Re, 1e-9)
        dpc = f * (L / Dh) * 0.5 * RHO * v * v
        num += q * dpc
        den += q
    # top-2 channel absolute share
    qs = sorted([abs(r["q_m3_s"]) for r in rows], reverse=True)
    total_abs = sum(qs)
    top2 = sum(qs[:2]) / max(total_abs, 1e-30) * 100.0
    return (num / den if den > 0 else float("nan")), top2


def sanity_checks():
    out = {
        "energy_balance": [],
        "mass_balance": [],
        "friction": [],
        "pressure_scaling": {},
        "k_eff": [],
        "fea_reaction": [],
        "steady_convergence": [],
        "v2_split": [],
    }
    max_eb = 0.0
    max_mb = 0.0
    for v in VARIANTS:
        for m in FLOWS:
            sw = load_sweep(v, m)
            if not sw:
                continue
            for s in sw:
                out["energy_balance"].append(
                    {
                        "case": tag(v, m),
                        "h": s["contact_conductance_w_m2k"],
                        "bonded": s["bonded"],
                        "error_pct": s["energy_balance_error_pct"],
                    }
                )
                out["mass_balance"].append(
                    {
                        "case": tag(v, m),
                        "h": s["contact_conductance_w_m2k"],
                        "bonded": s["bonded"],
                        "mass_balance_error_pct": s["mass_balance_error_pct"],
                    }
                )
                max_eb = max(max_eb, abs(s["energy_balance_error_pct"]))
                max_mb = max(max_mb, abs(s["mass_balance_error_pct"]))
    out["energy_balance_max_abs_pct"] = max_eb
    out["mass_balance_max_abs_pct"] = max_mb

    max_inout = 0.0
    max_mid = 0.0
    for v in VARIANTS:
        for m in FLOWS:
            fl = load_flow(v, m)
            if not fl:
                continue
            max_inout = max(max_inout, abs(fl.get("mass_balance_error_pct", 0.0)))
            max_mid = max(max_mid, abs(fl.get("mid_core_plane_mass_balance_pct", 0.0)))
            out["steady_convergence"].append(
                {
                    "case": tag(v, m),
                    "solver": fl.get("solver"),
                    "converged": fl.get("solver_converged"),
                    "rel_velocity_change": fl.get("rel_velocity_change"),
                    "avg_outer_count": fl.get("avg_outer_count"),
                    "mass_balance_error_pct": fl.get("mass_balance_error_pct"),
                    "mid_core_plane_mass_balance_pct": fl.get("mid_core_plane_mass_balance_pct"),
                    "dp_kpa": fl.get("dp_kpa"),
                    "dp_core_total_pa": fl.get("dp_core_total_pa"),
                }
            )
            out["k_eff"].append(
                {
                    "variant": v,
                    "mass_flow_kg_s": m,
                    "K_eff": fl.get("K_eff"),
                    "dp_pa": fl.get("dp_pa"),
                    "dp_core_total_pa": fl.get("dp_core_total_pa"),
                }
            )
    out["mass_balance_inlet_outlet_max_abs_pct"] = max_inout
    out["mid_core_mass_balance_max_abs_pct"] = max_mid

    # friction benchmark V1/V2 with exact ratios to Shah-London and minor-loss accounting
    for v in ["v1_serpentine", "v2_parallel"]:
        for m in FLOWS:
            fl = load_flow(v, m)
            if not fl:
                continue
            mdot = fl["mass_flow_kg_s"]
            Q = mdot / RHO
            if v == "v1_serpentine":
                w, h = 0.010, 0.011
                A_ch = w * h
                Dh = 4 * A_ch / (2 * (w + h))
                n_par = 1
                n_series = 7
                L = 0.112 * n_series
                v_ch = Q / (n_par * A_ch)
            else:
                w, h = 0.005, 0.011
                A_ch = w * h
                Dh = 4 * A_ch / (2 * (w + h))
                n_par = 12
                n_series = 1
                L = 0.098
                v_ch = Q / (n_par * A_ch)
            Re = RHO * v_ch * Dh / MU
            Po = fRe_rect(min(w, h) / max(w, h))
            f_lam = Po / Re
            dp_corr = f_lam * (L / Dh) * 0.5 * RHO * v_ch**2
            f_gn = gnielinski_f(Re)
            dp_core_total = fl.get("dp_core_total_pa", float("nan"))
            dp_core_static = fl.get("dp_core_static_pa", float("nan"))
            row = {
                "variant": v,
                "mass_flow_kg_s": mdot,
                "Re_channel": Re,
                "Dh_m": Dh,
                "v_channel_m_s": v_ch,
                "L_m": L,
                "fRe_rect": Po,
                "f_laminar": f_lam,
                "f_gnielinski": f_gn,
                "dp_correlation_pa": dp_corr,
                "dp_total_pa": fl.get("dp_pa"),
                "dp_core_total_pa": dp_core_total,
                "dp_core_static_pa": dp_core_static,
                "ratio_core_to_correlation": dp_core_total / max(dp_corr, 1e-12),
                "ratio_total_to_correlation": fl.get("dp_pa", float("nan")) / max(dp_corr, 1e-12),
                "regime": "laminar" if Re < 2300 else "transitional/turbulent",
            }
            if v == "v1_serpentine":
                dyn = 0.5 * RHO * v_ch**2
                row["k_uturn_inferred"] = (dp_core_total - dp_corr) / max(6.0 * dyn, 1e-12)
            else:
                dp_fw, top2 = _v2_flowweighted_shah(fl)
                row["dp_shah_flowweighted_pa"] = dp_fw
                row["ratio_core_to_flowweighted_shah"] = dp_core_total / max(dp_fw, 1e-12)
                row["top2_channel_abs_share_pct"] = top2
                row["channel_reverse_count"] = fl.get("channel_reverse_count")
            out["friction"].append(row)

    # pressure scaling log-log (total device dP and core total dP)
    for v in VARIANTS:
        pts_total = []
        pts_core = []
        for m in FLOWS:
            fl = load_flow(v, m)
            if fl:
                pts_total.append((m, fl.get("dp_pa")))
                pts_core.append((m, fl.get("dp_core_total_pa")))
        def fit(pts):
            pts = [(x, y) for x, y in pts if y is not None and y > 0]
            if len(pts) < 2:
                return None
            x = np.log([p[0] for p in pts])
            y = np.log([p[1] for p in pts])
            slope, intercept = np.polyfit(x, y, 1)
            return float(slope)
        out["pressure_scaling"][v] = {
            "exponent_total": fit(pts_total),
            "exponent_core": fit(pts_core),
        }

    # V2 channel split sum and reverse-flow summary
    for m in FLOWS:
        fl = load_flow("v2_parallel", m)
        if not fl or "channel_flow_pct" not in fl:
            continue
        out["v2_split"].append(
            {
                "mass_flow_kg_s": m,
                "sum_pct_of_mdot": fl.get("channel_flow_sum_pct_of_mdot"),
                "plane_balance_pct": fl.get("plane_mass_split_balance_pct"),
                "reverse_count": fl.get("channel_reverse_count"),
                "max_dev_pct": fl.get("maldistribution_max_dev_pct"),
                "pct": fl.get("channel_flow_pct"),
            }
        )
    sums = [abs(x["sum_pct_of_mdot"] - 100.0) for x in out["v2_split"] if x.get("sum_pct_of_mdot") is not None]
    out["v2_split_sum_max_abs_dev_pct"] = max(sums) if sums else None

    # FEA proof reaction equilibrium
    proof = json.loads((RES_FEA / "proof_v3.json").read_text()) if (RES_FEA / "proof_v3.json").exists() else None
    if proof:
        for c in proof.get("cases", []):
            out["fea_reaction"].append(
                {
                    "pressure_pa": c["pressure_pa"],
                    "sum_applied_fz_n": c.get("sum_applied_fz_n"),
                    "sum_reaction_fz_n": c.get("sum_reaction_fz_n"),
                    "force_equilibrium_error_pct": c.get("force_equilibrium_error_pct"),
                }
            )
        vals = [abs(c.get("force_equilibrium_error_pct", 0.0)) for c in proof.get("cases", [])]
        out["fea_equilibrium_max_abs_pct"] = max(vals) if vals else None

    (ROOT / "analysis" / "results" / "sanity_checks.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    return out


def plot_pareto():
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    for v in VARIANTS:
        xs, ys, ms = [], [], []
        for m in FLOWS:
            sw = load_sweep(v, m)
            fl = load_flow(v, m)
            dry = pick_dry(sw) if sw else None
            if not dry or not fl:
                continue
            xs.append(fl["dp_kpa"])
            ys.append(dry["pad1"]["t_max_c"])
            ms.append(m)
        if xs:
            ax.plot(xs, ys, marker="o", color=COLORS[v], label=VLABEL[v], lw=2)
            for x, y, m in zip(xs, ys, ms):
                ax.annotate(
                    f"{m:.2f}",
                    (x, y),
                    textcoords="offset points",
                    xytext=(5, 3),
                    fontsize=8,
                )
    xlo, xhi = ax.get_xlim()
    pad = 0.08 * (xhi - xlo)
    ax.set_xlim(xlo, xhi + pad)
    ax.set_xlabel("Total inlet-to-outlet pressure drop (kPa)")
    ax.set_ylabel("Peak Pad 1 temperature (°C)")
    ax.set_title(
        "Thermal-Hydraulic Pareto: Peak Pad 1 Temperature vs Pressure Drop\n(Dry bolted contact h = 2000 W/m²K; labels = kg/s)"
    )
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOTS / "01_pareto_thermal_hydraulic.png", dpi=300)
    plt.close(fig)


def plot_flow_curves():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for v in VARIANTS:
        md, rth_dry, rth_bond, pp = [], [], [], []
        for m in FLOWS:
            sw = load_sweep(v, m)
            fl = load_flow(v, m)
            if not sw or not fl:
                continue
            dry = pick_dry(sw)
            bond = pick_bonded(sw)
            md.append(m)
            rth_dry.append(dry["r_th_c_per_w"])
            rth_bond.append(bond["r_th_c_per_w"])
            pp.append(fl["pumping_power_w"])
        if md:
            axes[0].plot(md, rth_dry, "o-", color=COLORS[v], label=f"{VLABEL[v]} dry")
            axes[0].plot(
                md,
                rth_bond,
                "s--",
                color=COLORS[v],
                alpha=0.55,
                label=f"{VLABEL[v]} bonded",
            )
            axes[1].plot(md, pp, "o-", color=COLORS[v], label=VLABEL[v])
    axes[0].set_xlabel("Mass flow rate (kg/s)")
    axes[0].set_ylabel("Overall thermal resistance R_th (°C/W)")
    axes[0].set_title("R_th vs mass flow (R_th = (Tmax,Pad1 - T_in) / 200 W)")
    axes[0].grid(alpha=0.3)
    axes[0].legend(fontsize=7, ncol=2)
    axes[1].set_xlabel("Mass flow rate (kg/s)")
    axes[1].set_ylabel("Pumping power V_dot * dP (W)")
    axes[1].set_title("Pumping power vs mass flow")
    axes[1].grid(alpha=0.3)
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(PLOTS / "02_flow_sweep_curves.png", dpi=300)
    plt.close(fig)


def plot_contact_sensitivity():
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), sharex=True, sharey=False)
    for ai, m in enumerate(FLOWS):
        ax = axes[ai // 2][ai % 2]
        for v in VARIANTS:
            sw = load_sweep(v, m)
            if not sw:
                continue
            hs_c, ts = [], []
            bond_t = None
            for s in sw:
                if s["bonded"]:
                    bond_t = s["pad1"]["t_max_c"]
                elif s["contact_conductance_w_m2k"] is not None:
                    h = s["contact_conductance_w_m2k"]
                    if h <= 1.0001e5:
                        hs_c.append(h); ts.append(s["pad1"]["t_max_c"])
            order = np.argsort(hs_c)
            hs_c = np.array(hs_c)[order]; ts = np.array(ts)[order]
            ax.semilogx(hs_c, ts, "o-", color=COLORS[v], label=VLABEL[v])
            if bond_t is not None:
                ax.axhline(bond_t, color=COLORS[v], ls=":", lw=1, alpha=0.6)
                ax.plot([2.2e5], [bond_t], marker="*", ms=10, color=COLORS[v])
            for h_anchor, mk in [(2000.0, "s"), (8000.0, "D")]:
                vals = [s["pad1"]["t_max_c"] for s in sw if s["contact_conductance_w_m2k"] == h_anchor]
                if vals:
                    ax.plot([h_anchor], vals, mk, color="k", ms=5, mfc="none")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=7)
        ax.set_ylabel("Peak Pad 1 temperature (°C)")
        ax.set_title(f"m_dot = {m:.2f} kg/s")
        if ai >= 2:
            ax.set_xlabel("Contact conductance h (W/m^2*K)")
        else:
            ax.set_xlabel("")
        ax.tick_params(axis="x", labelbottom=True)
    fig.suptitle("Bolted Lid-to-Core Contact Conductance Sensitivity\nSquares = dry 2000, diamonds = foil shim 8000, stars/dotted = bonded (infinite h)", y=1.02)
    fig.tight_layout()
    fig.savefig(PLOTS / "03_contact_conductance_sensitivity.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_maldistribution():
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    width = 0.2
    x = np.arange(12)
    any_data = False
    for i, m in enumerate(FLOWS):
        fl = load_flow("v2_parallel", m)
        if not fl or "channel_flow_pct" not in fl:
            continue
        any_data = True
        ax.bar(
            x + (i - 1.5) * width,
            fl["channel_flow_pct"],
            width,
            label=f"{m:.2f} kg/s",
            edgecolor="none",
        )
    if not any_data:
        return
    ax.axhline(0.0, color="k", lw=0.9)
    ax.axhline(100.0 / 12.0, color="k", ls="--", lw=1, label="Equal split 8.333%")
    ax.set_xticks(x)
    ax.set_xticklabels([str(i + 1) for i in range(12)])
    ax.set_xlabel("Parallel channel index (Y = -38.5 mm to +38.5 mm; inlet aligned with channels 1-2)")
    ax.set_ylabel("Channel volumetric flow / inlet flow (%)")
    ax.set_title("V2 Header Flow Maldistribution Across 12 Parallel Channels\n(bars below zero are steady reverse flow, not a transient artifact)")
    ax.grid(alpha=0.3, axis="y")
    ax.legend(ncol=3, fontsize=8, loc="upper right")
    ax.set_ylim(min(-2.0, ax.get_ylim()[0] * 1.08), max(70.0, ax.get_ylim()[1] * 1.05))
    fig.tight_layout()
    fig.savefig(PLOTS / "04_v2_header_maldistribution.png", dpi=300)
    plt.close(fig)


def extract_pad_maps(field_path):
    nx, ny, nz = 196, 152, 39
    a = np.fromfile(field_path, dtype="<f4", count=nx * ny * nz).reshape(nz, ny, nx)
    dx = 0.196 / nx
    dy = 0.152 / ny
    x = -0.098 + (np.arange(nx) + 0.5) * dx
    y = -0.076 + (np.arange(ny) + 0.5) * dy
    top = a[38]  # z = 19.25 mm top pad cell layer

    def crop(x0, x1, y0, y1):
        ix = np.where((x >= x0) & (x <= x1))[0]
        iy = np.where((y >= y0) & (y <= y1))[0]
        sub = top[np.ix_(iy, ix)].copy()
        sub[sub < 15.0] = np.nan
        return sub

    return crop(-0.052, 0.0, -0.026, 0.026), crop(0.017, 0.051, -0.026, 0.026)


def plot_pad_maps():
    m = 0.04
    maps = {}
    vmin, vmax = 1e9, -1e9
    for v in VARIANTS:
        fp = RES_CFD / tag(v, m) / f"temperature_{tag(v, m)}_h2000.bin"
        if not fp.exists():
            return
        p1, p2 = extract_pad_maps(fp)
        maps[v] = (p1, p2)
        for arr in (p1, p2):
            vmin = min(vmin, np.nanmin(arr))
            vmax = max(vmax, np.nanmax(arr))
    fig, axes = plt.subplots(2, 3, figsize=(11, 7), constrained_layout=True)
    im = None
    for col, v in enumerate(VARIANTS):
        for row, (arr, padname) in enumerate(
            zip(maps[v], ["Pad 1 (150 W, 52 x 52 mm)", "Pad 2 (50 W, 34 x 52 mm)"])
        ):
            ax = axes[row][col]
            im = ax.imshow(
                arr,
                cmap="inferno",
                origin="lower",
                vmin=vmin,
                vmax=vmax,
                aspect="equal",
            )
            ax.set_title(f"{VLABEL[v]}\n{padname}")
            ax.set_xticks([])
            ax.set_yticks([])
    cbar = fig.colorbar(
        im, ax=axes.ravel().tolist(), shrink=0.8, label="Top-face temperature (°C)"
    )
    fig.suptitle(
        f"Top-Face Pad Temperature Maps at m_dot = {m:.2f} kg/s (dry contact 2000 W/m²K, shared scale)",
        y=1.02,
    )
    fig.savefig(PLOTS / "05_pad_temperature_maps.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_fluid_contours():
    m = 0.04
    slices = {}
    flow_meta = {}
    for v in VARIANTS:
        p = ROOT / "analysis" / "work" / "flow" / "slices" / f"slices_{tag(v, m)}.npz"
        if not p.exists():
            return
        slices[v] = np.load(p)
        fl = load_flow(v, m)
        if fl:
            flow_meta[v] = fl
    vmax_s = 0.0
    pmin_g = 0.0
    pmax_g = 0.0
    for v in VARIANTS:
        s = slices[v]
        mask = s["fluid_mid"] > 0
        vmax_s = max(vmax_s, float(np.nanmax(np.where(mask, s["speed_mid"], np.nan))))
        pg = np.where(mask, s["pressure_mid_gauge_pa"] / 1000.0, np.nan)
        pmin_g = min(pmin_g, float(np.nanmin(pg)))
        pmax_g = max(pmax_g, float(np.nanmax(pg)))
    dp_max = max([flow_meta[v]["dp_kpa"] for v in flow_meta] + [1e-9])
    pmax_g = max(pmax_g, dp_max * 0.0)
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.6), constrained_layout=True)
    for col, v in enumerate(VARIANTS):
        s = slices[v]
        x, y = s["x"] * 1000.0, s["y"] * 1000.0
        mask = s["fluid_mid"] > 0
        speed = np.where(mask, s["speed_mid"], np.nan)
        pres = np.where(mask, s["pressure_mid_gauge_pa"] / 1000.0, np.nan)
        pvmax = float(np.nanmax(pres))
        im0 = axes[0][col].imshow(speed, extent=[x.min(), x.max(), y.min(), y.max()],
                                   origin="lower", cmap="viridis", vmin=0, vmax=vmax_s, aspect="equal")
        axes[0][col].set_title(f"{VLABEL[v]}\nvelocity magnitude")
        im1 = axes[1][col].imshow(pres, extent=[x.min(), x.max(), y.min(), y.max()],
                                   origin="lower", cmap="coolwarm", vmin=pmin_g, vmax=pmax_g, aspect="equal")
        axes[1][col].set_title(f"gauge pressure (kPa)\npanel max={pvmax:.2f}, dP={flow_meta.get(v, {}).get('dp_kpa', float('nan')):.2f} kPa")
        for r in range(2):
            axes[r][col].set_xlabel("X (mm)"); axes[r][col].set_ylabel("Y (mm)")
    fig.colorbar(im0, ax=axes[0].ravel().tolist(), shrink=0.8, label="Velocity (m/s), shared")
    fig.colorbar(im1, ax=axes[1].ravel().tolist(), shrink=0.8, label="Gauge pressure (kPa), shared")
    fig.suptitle(f"Port-Centerline Coolant Contours at Z = 7.25 mm, m_dot = {m:.2f} kg/s (gauge referenced to outlet plane mean)", y=1.04)
    fig.savefig(PLOTS / "06_fluid_contours_z7p25.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_modal_shapes():
    figs = []
    for v in VARIANTS:
        csv = RES_FEA / f"modes_{v}.csv"
        tris_csv = RES_FEA / f"lid_tris_{v}.csv"
        if not csv.exists() or not tris_csv.exists():
            return
        data = np.loadtxt(csv, delimiter=",", skiprows=1)
        tris = np.loadtxt(tris_csv, delimiter=",", skiprows=1, dtype=int)
        figs.append((v, data, tris))
    fig, axes = plt.subplots(3, 3, figsize=(12, 10.5), constrained_layout=True)
    im = None
    for row, (v, data, tris) in enumerate(figs):
        x, y = data[:, 0] * 1000.0, data[:, 1] * 1000.0
        for mode in range(3):
            cols = {0: [4, 5, 6], 1: [7, 8, 9], 2: [10, 11, 12]}[mode]
            ux, uy, uz = data[:, cols[0]], data[:, cols[1]], data[:, cols[2]]
            mag = np.sqrt(ux ** 2 + uy ** 2 + uz ** 2)
            mmax = max(float(np.nanmax(mag)), 1e-12)
            magn = mag / mmax
            ax = axes[row][mode]
            im = ax.tripcolor(x, y, tris, magn, cmap="viridis", vmin=0.0, vmax=1.0, shading="gouraud")
            ax.set_aspect("equal")
            ax.set_title(f"{VLABEL[v]} Mode {mode+1}")
            ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("Top Lid Surface Modal Deflection Shapes (Mode 1, 2, 3; normalized displacement magnitude)", y=1.03)
    cb = fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.75, pad=0.02, label="Normalized displacement magnitude")
    cb.set_ticks([0.0, 0.25, 0.5, 0.75, 1.0])
    fig.savefig(PLOTS / "07_modal_shapes.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_modal_spectrum():
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = np.arange(6)
    width = 0.26
    ok = False
    for i, v in enumerate(VARIANTS):
        p = RES_FEA / f"modal_{v}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        ax.bar(
            x + (i - 1) * width,
            d["frequencies_hz"],
            width,
            color=COLORS[v],
            label=VLABEL[v],
        )
        ok = True
    if not ok:
        return
    ax.axhline(100.0, color="k", ls="--", lw=1.2, label="Launch target 100 Hz")
    ax.set_xticks(x)
    ax.set_xticklabels([f"Mode {i + 1}" for i in range(6)])
    ax.set_ylabel("Natural frequency (Hz)")
    ax.set_title(
        "Dry Assembly Modal Frequencies, M5-Lug Fixed, 1.0 kg Pad 1 + 0.5 kg Pad 2"
    )
    ax.set_yscale("log")
    ax.grid(alpha=0.3, axis="y")
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOTS / "08_modal_frequency_spectrum.png", dpi=300)
    plt.close(fig)


def plot_sanity(sc):
    fr = sc.get("friction", [])
    if not fr:
        return
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    # panel 0: core total pressure drop vs Shah-London straight friction
    for v in ["v1_serpentine", "v2_parallel"]:
        rows = sorted([r for r in fr if r["variant"] == v], key=lambda r: r["mass_flow_kg_s"])
        if not rows:
            continue
        md = [r["mass_flow_kg_s"] for r in rows]
        axes[0].plot(
            md,
            [r["dp_core_total_pa"] / 1000.0 for r in rows],
            "o-",
            color=COLORS[v],
            label=f"{VLABEL[v]} steady core total dP",
        )
        axes[0].plot(
            md,
            [r["dp_correlation_pa"] / 1000.0 for r in rows],
            "s--",
            color=COLORS[v],
            alpha=0.55,
            label=f"{VLABEL[v]} Shah-London straight friction",
        )
        if v == "v2_parallel":
            axes[0].plot(
                md,
                [r.get("dp_shah_flowweighted_pa", float("nan")) / 1000.0 for r in rows],
                "d:",
                color=COLORS[v],
                alpha=0.8,
                label="V2 Shah-London at actual channel flows",
            )
    axes[0].set_yscale("log")
    axes[0].set_xlabel("Mass flow (kg/s)")
    axes[0].set_ylabel("Pressure drop (kPa)")
    axes[0].set_title("Core pressure drop vs laminar friction")
    axes[0].grid(alpha=0.3, which="both")
    axes[0].legend(fontsize=6.5, loc="lower right")
    # panel 1: scaling exponents, total and core
    for v in VARIANTS:
        pts = []
        for m in FLOWS:
            fl = load_flow(v, m)
            if fl:
                pts.append((m, fl["dp_pa"]))
        pts = sorted(pts)
        ex_t = sc.get("pressure_scaling", {}).get(v, {}).get("exponent_total")
        if len(pts) >= 2:
            axes[1].loglog(
                [p[0] for p in pts],
                [p[1] for p in pts],
                "o-",
                color=COLORS[v],
                label=f"{VLABEL[v]} total n={ex_t:.2f}" if ex_t is not None else f"{VLABEL[v]} total",
            )
        ptsc = sorted((m, load_flow(v, m).get("dp_core_total_pa")) for m in FLOWS if load_flow(v, m))
        ptsc = [(x, y) for x, y in ptsc if y and y > 0]
        ex_c = sc.get("pressure_scaling", {}).get(v, {}).get("exponent_core")
        if len(ptsc) >= 2:
            axes[1].loglog(
                [p[0] for p in ptsc],
                [p[1] for p in ptsc],
                "s--",
                color=COLORS[v],
                alpha=0.55,
                label=f"{VLABEL[v]} core n={ex_c:.2f}" if ex_c is not None else f"{VLABEL[v]} core",
            )
    axes[1].set_xlabel("Mass flow (kg/s)")
    axes[1].set_ylabel("Pressure drop (Pa)")
    axes[1].set_title("Pressure-drop scaling (log-log)")
    axes[1].set_xticks(FLOWS)
    axes[1].set_xticklabels([f"{m:.2f}" for m in FLOWS])
    axes[1].xaxis.set_minor_formatter(NullFormatter())
    axes[1].grid(alpha=0.3, which="both")
    axes[1].legend(fontsize=6.5, loc="best")
    # panel 2: energy balance / mass balance summary
    eb = [abs(r["error_pct"]) for r in sc.get("energy_balance", [])]
    if eb:
        axes[2].hist(eb, bins=np.linspace(0.0, max(1.0, max(eb) * 1.1), 25), color="#4c78a8", edgecolor="white")
        axes[2].axvline(1.0, color="r", ls="--", label="1% target")
        axes[2].set_xlim(0.0, max(1.05, max(eb) * 1.12))
        axes[2].set_xlabel("|Energy balance error| (%)")
        axes[2].set_ylabel("Count")
        axes[2].set_title(f"CHT balance (max energy {max(eb):.3f}%, max mass {sc.get('mass_balance_max_abs_pct', 0):.3f}%)")
        axes[2].legend()
        axes[2].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(PLOTS / "09_sanity_checks.png", dpi=300)
    plt.close(fig)


def main():
    sc = sanity_checks()
    plot_pareto()
    plot_flow_curves()
    plot_contact_sensitivity()
    plot_maldistribution()
    plot_pad_maps()
    plot_fluid_contours()
    plot_modal_shapes()
    plot_modal_spectrum()
    plot_sanity(sc)
    print("plots written to", PLOTS)
    print("energy balance max abs %:", sc.get("energy_balance_max_abs_pct"))
    print("mass balance max abs %:", sc.get("mass_balance_max_abs_pct"))
    for r in sc.get("friction", []):
        print(
            "fric",
            r["variant"],
            r["mass_flow_kg_s"],
            "Re",
            round(r["Re_channel"], 1),
            "dp_core_total",
            round(r["dp_core_total_pa"], 1),
            "dp_corr",
            round(r["dp_correlation_pa"], 1),
            "ratio",
            round(r["ratio_core_to_correlation"], 2),
        )


if __name__ == "__main__":
    main()
