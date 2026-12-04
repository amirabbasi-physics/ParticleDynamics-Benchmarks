#!/usr/bin/env python3
"""
Generate 300 DPI benchmark showcase figures for ParticleDynamics-Benchmarks
directly from the archived ParticleDynamics v1.2.0 CSV files in data/.

All throughput values and speedup ratios are computed in steps/s.

Usage:
    python3 scripts/make_showcase_figures.py
"""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIGS = ROOT / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

C_PD       = "#0072B2"   # ParticleDynamics v1.2.0 primary (Deep Blue)
C_PD_LIGHT = "#56B4E9"   # ParticleDynamics v1.2.0 NVT (Sky Blue)
C_PD_ALT   = "#009E73"   # ParticleDynamics v1.2.0 NPT-CR / M=2 RESPA (Teal)
C_PD_TINT  = "#E6F4F1"
C_CUPO     = "#7F3C8D"   # OpenMM 8.4 + NVIDIA cuPotential 0.3.5 (Purple)
C_OMM      = "#94A3B8"   # Stock OpenMM 8.4 CUDA (Slate Gray)
C_GMX      = "#D97706"   # GROMACS 2026.2 GPU (Amber)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.0,
    "axes.titlesize": 10.4,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.3,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 7.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 300,
})


def load_csv(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def make_fig1_biomolecular():
    rows = load_csv("biomolecular_rtx3090.csv")
    by_key = {(r["system"], r["protocol"], r["ensemble"]): r for r in rows}
    systems = ["dhfr", "tyk2", "bace", "apoa1", "water_100k"]
    sys_labels = [
        "DHFR\n(23.6k)",
        "TYK2\n(48.9k)",
        "BACE\n(70.0k)",
        "ApoA1\n(92.2k)",
        "Water 100k\n(100.0k)",
    ]

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.8, 6.7), gridspec_kw={"width_ratios": [1.02, 1.08]})
    y = np.arange(len(systems))
    h = 0.20

    # --- Panel (a): Truncated-LJ PME 0.90 nm ---
    r_omm_npt = [float(by_key[(s, "PME_0.90nm", "NPT-MC")]["openmm_stock_sps"]) /
                 float(by_key[(s, "PME_0.90nm", "NPT-MC")]["openmm_cupotential_sps"]) for s in systems]
    r_pd_nvt  = [float(by_key[(s, "PME_0.90nm", "NVT")]["pd_v120_m1_sps"]) /
                 float(by_key[(s, "PME_0.90nm", "NVT")]["openmm_cupotential_sps"]) for s in systems]
    r_pd_mc   = [float(by_key[(s, "PME_0.90nm", "NPT-MC")]["pd_v120_m1_sps"]) /
                 float(by_key[(s, "PME_0.90nm", "NPT-MC")]["openmm_cupotential_sps"]) for s in systems]
    r_pd_cr   = [float(by_key[(s, "PME_0.90nm", "NPT-CR")]["pd_v120_m1_sps"]) /
                 float(by_key[(s, "PME_0.90nm", "NPT-CR")]["openmm_cupotential_sps"]) for s in systems]
    r_pd_respa = [float(by_key[(s, "PME_0.90nm", "NVT")]["pd_v120_m2_respa_sps"]) /
                  float(by_key[(s, "PME_0.90nm", "NVT")]["openmm_cupotential_sps"]) for s in systems]

    xmaxL = max(1.48, max(r_pd_nvt + r_pd_mc + r_pd_cr + r_pd_respa) + 0.38)
    axL.axvspan(1.0, xmaxL, color=C_PD_TINT, alpha=0.50, zorder=0)
    axL.axvline(1.0, color=C_CUPO, ls="--", lw=1.6, zorder=2)

    b1 = axL.barh(y - 1.5*h, r_omm_npt, height=h*0.88, color=C_OMM, edgecolor="#475569", lw=0.5,
                  label="Stock OpenMM 8.4 CUDA (NPT-MC)", zorder=3)
    b2 = axL.barh(y - 0.5*h, r_pd_nvt, height=h*0.88, color=C_PD_LIGHT, edgecolor="#0B3C5D", lw=0.5,
                  label="PD v1.2.0 NVT (M=1, B2*g P=5, :df64)", zorder=3)
    b3 = axL.barh(y + 0.5*h, r_pd_mc, height=h*0.88, color=C_PD, edgecolor="#0B3C5D", lw=0.5,
                  label="PD v1.2.0 NPT-MC (M=1)", zorder=3)
    b4 = axL.barh(y + 1.5*h, r_pd_cr, height=h*0.88, color=C_PD_ALT, edgecolor="#064E3B", lw=0.5,
                  label="PD v1.2.0 NPT-CR (M=1)", zorder=3)
    axL.scatter(r_pd_respa, y - 0.5*h, marker="D", s=28, color="#0B3C5D", edgecolor="white", lw=0.5,
                zorder=5, label="PD v1.2.0 NVT M=2 RESPA")

    for i, bar in enumerate(b1):
        w = bar.get_width()
        axL.text(w + 0.015, bar.get_y() + bar.get_height()/2, f"{w:.2f}×", va="center", ha="left", fontsize=7.5, color="#475569")
    for i, bar in enumerate(b2):
        w = max(bar.get_width(), r_pd_respa[i])
        axL.text(w + 0.025, bar.get_y() + bar.get_height()/2, f"{bar.get_width():.2f}× (M2: {r_pd_respa[i]:.2f}×)",
                 va="center", ha="left", fontsize=7.3, color="#0B3C5D")
    for bars in (b3, b4):
        for bar in bars:
            w = bar.get_width()
            axL.text(w + 0.015, bar.get_y() + bar.get_height()/2, f"{w:.2f}×",
                     va="center", ha="left", fontsize=7.6, fontweight="bold", color="#0B3C5D")

    axL.text(1.01, -0.58, "OpenMM + cuPotential 0.3.5 = 1.00×",
             color=C_CUPO, fontsize=8.2, fontweight="bold", va="bottom", ha="left")
    axL.set_yticks(y)
    axL.set_yticklabels(sys_labels, fontweight="bold")
    axL.invert_yaxis()
    axL.set_xlim(0.0, xmaxL)
    axL.set_ylim(len(systems) - 0.42, -0.78)
    axL.set_xlabel("Throughput Ratio vs. OpenMM 8.4 + cuPotential 0.3.5  (steps/s, higher is faster)")
    axL.set_title("(a) Truncated-LJ PME 0.90 nm — Biomolecular & 100k Water (4 fs HMR)", pad=58)
    axL.grid(True, axis="x", alpha=0.28, zorder=1)
    axL.spines["top"].set_visible(False)
    axL.spines["right"].set_visible(False)
    axL.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), ncol=2, frameon=True,
               facecolor="white", edgecolor="#CBD5E1", fontsize=7.3)

    # --- Panel (b): Full Lattice Dispersion LJPME 0.70 nm ---
    r2_omm = [float(by_key[(s, "LJPME_0.70nm", "NPT-MC")]["openmm_stock_sps"]) /
              float(by_key[(s, "LJPME_0.70nm", "NPT-MC")]["openmm_cupotential_sps"]) for s in systems]
    r2_nvt = [float(by_key[(s, "LJPME_0.70nm", "NVT")]["pd_v120_m1_sps"]) /
              float(by_key[(s, "LJPME_0.70nm", "NVT")]["openmm_cupotential_sps"]) for s in systems]
    r2_mc  = [float(by_key[(s, "LJPME_0.70nm", "NPT-MC")]["pd_v120_m1_sps"]) /
              float(by_key[(s, "LJPME_0.70nm", "NPT-MC")]["openmm_cupotential_sps"]) for s in systems]
    r2_cr  = [float(by_key[(s, "LJPME_0.70nm", "NPT-CR")]["pd_v120_m1_sps"]) /
              float(by_key[(s, "LJPME_0.70nm", "NPT-CR")]["openmm_cupotential_sps"]) for s in systems]
    r2_m2  = [float(by_key[(s, "LJPME_0.70nm", "NVT")]["pd_v120_m2_respa_sps"]) /
              float(by_key[(s, "LJPME_0.70nm", "NVT")]["openmm_cupotential_sps"]) for s in systems]

    ljpme_wins = sum(v > 1.0 for v in (r2_nvt + r2_mc + r2_cr))
    xmaxR = max(2.15, max(r2_nvt + r2_mc + r2_cr + r2_m2) + 0.52)
    axR.axvspan(1.0, xmaxR, color=C_PD_TINT, alpha=0.50, zorder=0)
    axR.axvline(1.0, color=C_CUPO, ls="--", lw=1.6, zorder=2)

    rb1 = axR.barh(y - 1.5*h, r2_omm, height=h*0.88, color=C_OMM, edgecolor="#475569", lw=0.5,
                   label="Stock OpenMM 8.4 LJPME (NPT-MC)", zorder=3)
    rb2 = axR.barh(y - 0.5*h, r2_nvt, height=h*0.88, color=C_PD_LIGHT, edgecolor="#0B3C5D", lw=0.5,
                   label="PD v1.2.0 LJPME NVT (M=1)", zorder=3)
    rb3 = axR.barh(y + 0.5*h, r2_mc, height=h*0.88, color=C_PD, edgecolor="#0B3C5D", lw=0.5,
                   label="PD v1.2.0 LJPME NPT-MC (M=1)", zorder=3)
    rb4 = axR.barh(y + 1.5*h, r2_cr, height=h*0.88, color=C_PD_ALT, edgecolor="#064E3B", lw=0.5,
                   label="PD v1.2.0 LJPME NPT-CR (M=1)", zorder=3)
    axR.scatter(r2_m2, y - 0.5*h, marker="D", s=28, color="#0B3C5D", edgecolor="white", lw=0.5,
                zorder=5, label="PD v1.2.0 LJPME NVT M=2 RESPA")

    for bar in rb1:
        w = bar.get_width()
        axR.text(w + 0.02, bar.get_y() + bar.get_height()/2, f"{w:.2f}×", va="center", ha="left", fontsize=7.5, color="#475569")
    for i, bar in enumerate(rb2):
        w = max(bar.get_width(), r2_m2[i])
        axR.text(w + 0.03, bar.get_y() + bar.get_height()/2, f"{bar.get_width():.2f}× (M2: {r2_m2[i]:.2f}×)",
                 va="center", ha="left", fontsize=7.3, color="#0B3C5D")
    for i, bar in enumerate(rb3):
        w = bar.get_width()
        vs_omm = float(by_key[(systems[i], "LJPME_0.70nm", "NPT-MC")]["speedup_vs_openmm_m1"])
        axR.text(w + 0.02, bar.get_y() + bar.get_height()/2, f"{w:.2f}× ({vs_omm:.1f}× OMM)",
                 va="center", ha="left", fontsize=7.4, fontweight="bold", color="#0B3C5D")
    for bar in rb4:
        w = bar.get_width()
        axR.text(w + 0.02, bar.get_y() + bar.get_height()/2, f"{w:.2f}×",
                 va="center", ha="left", fontsize=7.5, fontweight="bold", color="#065F46")

    axR.text(1.01, -0.58, "OpenMM + cuPotential 0.3.5 = 1.00×",
             color=C_CUPO, fontsize=8.2, fontweight="bold", va="bottom", ha="left")
    axR.set_yticks(y)
    axR.set_yticklabels(sys_labels, fontweight="bold")
    axR.invert_yaxis()
    axR.set_xlim(0.0, xmaxR)
    axR.set_ylim(len(systems) - 0.42, -0.78)
    axR.set_xlabel("Throughput Ratio vs. OpenMM 8.4 + cuPotential 0.3.5  (steps/s, higher is faster)")
    axR.set_title(f"(b) Full 1/r⁶ LJPME 0.70 nm — {ljpme_wins}/15 Faster than cuPotential", pad=58)
    axR.grid(True, axis="x", alpha=0.28, zorder=1)
    axR.spines["top"].set_visible(False)
    axR.spines["right"].set_visible(False)
    axR.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), ncol=2, frameon=True,
               facecolor="white", edgecolor="#CBD5E1", fontsize=7.3)

    fig.suptitle("ParticleDynamics v1.2.0 vs. OpenMM 8.4 & NVIDIA cuPotential 0.3.5 — RTX 3090 (steps/s)",
                 fontsize=11.8, fontweight="bold", color="#0B3C5D", y=0.985)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out = FIGS / "fig1_biomolecular_benchmarks.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {out}")


def make_fig2_fluids_and_accuracy():
    f_rows = load_csv("general_fluids_rtx3090.csv")
    a_rows = load_csv("force_accuracy_parity.csv")
    f_map = {(r["system"], r["rc_nm"], r["ensemble_thermostat"]): r for r in f_rows}

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.8, 5.8), gridspec_kw={"width_ratios": [1.18, 1.0]})

    specs = [
        ("Argon 10k — NVT (CSVR)",          ("argon_10k",  "0.85125", "NVT_CSVR_Vrescale"),  "gmx"),
        ("Argon 100k — NVT (CSVR)",         ("argon_100k", "0.85125", "NVT_CSVR_Vrescale"),  "gmx"),
        ("SPC/E 30k (0.9 nm) — NVT",        ("spce_water", "0.90",    "NVT_CSVR_Vrescale"),  "gmx"),
        ("SPC/E 30k (0.9 nm) — NPT",        ("spce_water", "0.90",    "NPT_CRescale"),       "gmx"),
        ("5M NaCl 31.8k (0.9 nm) — NVT",    ("nacl_5m",    "0.90",    "NVT_CSVR_Vrescale"),  "gmx"),
        ("5M NaCl 31.8k (0.9 nm) — NPT",    ("nacl_5m",    "0.90",    "NPT_CRescale"),       "gmx"),
        ("Argon 10k — NVT (BAOAB)",         ("argon_10k",  "0.85125", "NVT_BAOAB_Langevin"), "cupo"),
        ("Argon 100k — NVE",                ("argon_100k", "0.85125", "NVE"),                "cupo"),
        ("SPC/E 30k (1.0 nm) — NVT",        ("spce_water", "1.00",    "NVT_BAOAB_Langevin"), "cupo"),
        ("SPC/E 30k (1.0 nm) — NPT-MC",     ("spce_water", "1.00",    "NPT_MC"),             "cupo"),
        ("5M NaCl 31.8k (1.0 nm) — NVT",    ("nacl_5m",    "1.00",    "NVT_BAOAB_Langevin"), "cupo"),
        ("5M NaCl 31.8k (1.0 nm) — NPT-MC", ("nacl_5m",    "1.00",    "NPT_MC"),             "cupo"),
    ]
    labels, ratios, colors, sps_txt = [], [], [], []
    gmx_ratios, cupo_ratios = [], []
    for lbl, key, ref in specs:
        r = f_map[key]
        pd_v = float(r["pd_v120_sps"])
        base = float(r["gromacs_2026_2_gpu_sps"]) if ref == "gmx" else float(r["openmm_cupotential_sps"])
        ratio = pd_v / base
        labels.append(lbl)
        ratios.append(ratio)
        colors.append(C_GMX if ref == "gmx" else C_CUPO)
        sps_txt.append(f"{ratio:.2f}×  ({pd_v:,.0f} vs {base:,.0f} steps/s)")
        (gmx_ratios if ref == "gmx" else cupo_ratios).append(ratio)

    y = np.arange(len(specs))
    xmax = max(3.35, max(ratios) + 1.25)
    axL.axvspan(1.0, xmax, color=C_PD_TINT, alpha=0.45, zorder=0)
    axL.axvline(1.0, color="#334155", ls="--", lw=1.4, zorder=2)
    bars = axL.barh(y, ratios, height=0.66, color=colors, edgecolor="#1E293B", lw=0.5, alpha=0.90, zorder=3)
    for bar, txt in zip(bars, sps_txt):
        w = bar.get_width()
        axL.text(w + 0.03, bar.get_y() + bar.get_height()/2, txt,
                 va="center", ha="left", fontsize=7.3, fontweight="bold", color="#0F172A")

    axL.legend(
        handles=[
            Patch(facecolor=C_GMX, edgecolor="#1E293B", lw=0.5,
                  label=f"vs. GROMACS 2026.2 GPU ({min(gmx_ratios):.2f}×–{max(gmx_ratios):.2f}×)"),
            Patch(facecolor=C_CUPO, edgecolor="#1E293B", lw=0.5,
                  label=f"vs. OpenMM 8.4 + cuPotential 0.3.5 ({min(cupo_ratios):.2f}×–{max(cupo_ratios):.2f}×)"),
        ],
        loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=True,
        facecolor="white", edgecolor="#CBD5E1", fontsize=7.3
    )
    axL.set_yticks(y)
    axL.set_yticklabels(labels, fontsize=7.9, fontweight="bold")
    axL.invert_yaxis()
    axL.set_xlim(0.0, xmax)
    axL.set_xlabel("ParticleDynamics v1.2.0 Speedup Factor  (steps/s, 1.0× = Baseline Engine)")
    axL.set_title("(a) Liquids & 5M Electrolytes Throughput (RTX 3090, M=1)", pad=28)
    axL.grid(True, axis="x", alpha=0.28, zorder=1)
    axL.spines["top"].set_visible(False)
    axL.spines["right"].set_visible(False)

    # --- Panel (b): Force Accuracy Parity ---
    a_labels = [
        "Argon 10k\n(0.85 nm)",
        "Argon 100k\n(0.85 nm)",
        "SPC/E 30k\n(0.90 nm)",
        "SPC/E 30k\n(1.00 nm)",
        "5M NaCl\n(0.90 nm)",
        "5M NaCl\n(1.00 nm)",
    ]
    x = np.arange(len(a_rows))
    w = 0.25
    pd_e   = [float(r["pd_rel_dF"]) for r in a_rows]
    cupo_e = [float(r["openmm_cupo_rel_dF"]) for r in a_rows]
    gmx_e  = [float(r["gromacs_rel_dF"]) for r in a_rows]
    n_rank1 = sum(1 for i in range(len(a_rows)) if pd_e[i] < min(cupo_e[i], gmx_e[i]))

    axR.bar(x - w, pd_e, width=w*0.92, color=C_PD, edgecolor="#0B3C5D", lw=0.5,
            label=f"ParticleDynamics v1.2.0 (#1 on {n_rank1}/{len(a_rows)})", zorder=3)
    axR.bar(x, cupo_e, width=w*0.92, color=C_CUPO, edgecolor="#4A1D54", lw=0.5,
            label="OpenMM 8.4 + cuPotential 0.3.5", zorder=3)
    axR.bar(x + w, gmx_e, width=w*0.92, color=C_GMX, edgecolor="#78350F", lw=0.5,
            label="GROMACS 2026.2 GPU", zorder=3)

    for i, val in enumerate(pd_e):
        if val < min(cupo_e[i], gmx_e[i]):
            axR.text(x[i] - w, val * 1.18, "#1", ha="center", va="bottom",
                     fontsize=7.6, fontweight="bold", color=C_PD)

    axR.set_yscale("log")
    axR.set_ylim(2.5e-6, 1.8e-3)
    axR.set_xticks(x)
    axR.set_xticklabels(a_labels, fontsize=8.0, fontweight="bold")
    axR.set_ylabel("Relative RMS Force Error vs. 128³ Float64 Ewald  (↓ better)")
    axR.set_title(f"(b) Single-Frame Force Accuracy — Rank #1 on {n_rank1} / {len(a_rows)} Systems", pad=28)
    axR.grid(True, which="both", axis="y", alpha=0.26, zorder=1)
    axR.spines["top"].set_visible(False)
    axR.spines["right"].set_visible(False)
    axR.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, frameon=True,
               facecolor="white", edgecolor="#CBD5E1", fontsize=7.1)

    fig.suptitle("General-Purpose Liquids, 5M Electrolytes & Exact-Ewald Force Accuracy — RTX 3090",
                 fontsize=11.8, fontweight="bold", color="#0B3C5D", y=0.985)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out = FIGS / "fig2_fluids_and_accuracy.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {out}")


def verify_all_csvs():
    for fn in sorted(DATA.glob("*.csv")):
        with open(fn, newline="") as f:
            rows = list(csv.DictReader(f))
            assert len(rows) > 0, f"Empty CSV: {fn}"
            for i, r in enumerate(rows):
                assert None not in r, f"Extra columns in {fn} row {i}: {r}"
                assert all(v is not None for v in r.values()), f"Missing columns in {fn} row {i}: {r}"
        print(f"CSV OK: {fn.name:36s} ({len(rows)} rows)")


if __name__ == "__main__":
    verify_all_csvs()
    make_fig1_biomolecular()
    make_fig2_fluids_and_accuracy()
