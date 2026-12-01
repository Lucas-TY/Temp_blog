#!/usr/bin/env python
"""Poster figures for the SpecAcc final project.

Reads data/*.csv (the summary CSVs of the SpecAcc report) and writes figs/*.svg.
Usage: python make_figs.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figs")
os.makedirs(FIG, exist_ok=True)


def rd(name):
    return pd.read_csv(os.path.join(HERE, "data", name + ".csv"))


A, SH, PB, SP = rd("accept_summary"), rd("shape"), rd("position_bucket"), rd("speed")
MAIN = A[A.seed == 0]
BASE = {"to": "to-k2", "rs": "rs-k2-tdf", "block": "block-k2-tdf"}
VERS = ["to", "rs", "block"]
VNAME = {"to": "Target-only", "rs": "Rejection sampling", "block": "Block"}
VSHORT = {"to": "TO", "rs": "RS", "block": "Block"}
NAME = {"humaneval": "HumanEval", "livecodebench": "LiveCodeBench", "gsm8k": "GSM8K", "math500": "MATH-500",
        "aime": "AIME", "mmlu": "MMLU", "ceval": "C-Eval", "financeqa": "FinanceQA", "simpleqa": "SimpleQA",
        "mtbench": "MT-Bench"}

# colors: verifier identity = first three categorical slots (validated all-pairs on a light surface)
C = {"to": "#2a78d6", "rs": "#eb6834", "block": "#1baf7a"}
INK, INK2, MUTED, GRID, SURF = "#1c1c1a", "#52514e", "#8a8983", "#e4e3de", "#ffffff"
BUCKET = {"flat": "#2f3b4c", "medium": "#8b96a8", "sharp": "#dcdfe5"}
RS_RAMP = LinearSegmentedColormap.from_list("rs", ["#fdeee6", "#f8c9b3", "#f19a74", "#eb6834", "#bd4a1c", "#8a3410"])
K_RAMP = {2: "#8fdcc0", 3: "#1baf7a", 5: "#0b6b49"}

plt.rcParams.update({
    "font.family": "Lato", "font.size": 15, "svg.fonttype": "path",
    "text.color": INK, "axes.labelcolor": INK2, "axes.labelsize": 15,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 14, "ytick.labelsize": 14,
    "axes.edgecolor": "#bdbcb6", "axes.linewidth": 1.0, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 6, "ytick.major.pad": 6,
    "grid.color": GRID, "grid.linewidth": 1.0, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 14, "legend.handletextpad": 0.4, "legend.columnspacing": 1.4,
    "savefig.transparent": True,
})

# scenario order: sharpest first (share of sharp positions at T_t = 1, target-only run)
_sh1 = SH[(SH.src == "to-k2") & np.isclose(SH["T"], 1.0)].set_index("scenario")
ORDER = list(_sh1["sharp%"].sort_values(ascending=False).index)


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".svg"))
    if os.environ.get("PREVIEW_DIR"):
        fig.savefig(os.path.join(os.environ["PREVIEW_DIR"], name + ".png"), dpi=110, transparent=False,
                    facecolor="white")
    plt.close(fig)


def ver_handles(marker=True):
    if marker:
        return [Line2D([], [], marker="o", ls="", ms=10, mfc=C[v], mec=SURF, mew=1.5, label=VNAME[v]) for v in VERS]
    return [Patch(fc=C[v], ec="none", label=VNAME[v]) for v in VERS]


# ------------------------------------------------------------------ 1. scenario shape -> tau -> speed-up
def fig_scenarios():
    y = np.arange(len(ORDER))
    fig = plt.figure(figsize=(6.8, 4.9))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.3, 1.45, 0.5], wspace=0.15, left=0.225, right=0.99, top=0.79,
                          bottom=0.125)
    ax = fig.add_subplot(gs[0])
    left = np.zeros(len(ORDER))
    for b in ("flat", "medium", "sharp"):
        w = _sh1.loc[ORDER, b + "%"].values
        ax.barh(y, w, left=left, height=0.58, color=BUCKET[b], edgecolor=SURF, linewidth=2)
        left += w
    for i, s in enumerate(ORDER):
        ax.text(97, i, f"{_sh1.loc[s, 'sharp%']:.0f}% sharp", ha="right", va="center", fontsize=12.5, color=INK)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100], ["0", "50", "100%"])
    ax.get_xticklabels()[-1].set_ha("right")
    ax.set_yticks(y, [NAME[s] for s in ORDER], color=INK, fontsize=14)
    ax.set_ylim(len(ORDER) - 0.45, -0.55)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("share of positions")
    ax.legend(handles=[Patch(fc=BUCKET[b], ec="none", label=lab) for b, lab in
                       (("flat", "flat"), ("medium", "medium"), ("sharp", "sharp"))],
              loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=3, fontsize=12, handlelength=0.8,
              columnspacing=0.5, handletextpad=0.3, borderaxespad=0.2)
    ax.text(0, 1.125, "Position mix", transform=ax.transAxes, fontsize=14, color=INK, weight="bold")

    ax2 = fig.add_subplot(gs[1], sharey=ax)
    tau = MAIN[MAIN.tag.isin(BASE.values()) & np.isclose(MAIN["T"], 1.0)].pivot(index="scenario", columns="ver",
                                                                                 values="tau")
    for i, s in enumerate(ORDER):
        r = tau.loc[s]
        ax2.plot([r.min(), r.max()], [i, i], color="#c9c8c2", lw=1.2, zorder=1)
    for j, v in enumerate(VERS):
        ax2.scatter(tau.loc[ORDER, v], y + 0.17 * (j - 1), s=95, color=C[v], edgecolor=SURF, linewidth=1.5, zorder=3)
    ax2.axvline(3, color=MUTED, lw=1)
    ax2.text(2.985, len(ORDER) - 0.62, "max 3", ha="right", va="bottom", fontsize=12, color=MUTED)
    ax2.set_xlim(2.15, 3.02)
    ax2.set_xticks([2.2, 2.4, 2.6, 2.8, 3.0])
    ax2.grid(axis="x")
    ax2.tick_params(labelleft=False)
    ax2.spines["left"].set_visible(False)
    ax2.set_xlabel("τ, tokens per verify step")
    ax2.legend(handles=[Line2D([], [], marker="o", ls="", ms=9, mfc=C[v], mec=SURF, mew=1.2, label=VSHORT[v])
                        for v in VERS], loc="lower left", bbox_to_anchor=(-0.04, 1.0), ncol=3, fontsize=12,
               columnspacing=0.5, handletextpad=0.05, borderaxespad=0.2)
    ax2.text(0, 1.125, "Accepted length, k = 2", transform=ax2.transAxes, fontsize=14, color=INK, weight="bold")

    ax3 = fig.add_subplot(gs[2], sharey=ax)
    su = SP[(SP.tag == BASE["rs"]) & np.isclose(SP["T"], 1.0)].set_index("scenario").speedup
    for i, s in enumerate(ORDER):
        ax3.text(0.5, i, f"{su[s]:.2f}×", ha="center", va="center", fontsize=14.5, color=INK)
    ax3.axis("off")
    ax3.text(0.5, 1.125, "Speed-up", transform=ax3.transAxes, fontsize=14, color=INK, weight="bold", ha="center")
    save(fig, "scenarios")
    return tau, su


# ------------------------------------------------------------------ 2. draft temperature x target temperature
def fig_temperature():
    temps = [0.3, 0.6, 1.0, 1.2]
    r = MAIN[MAIN.tag.str.match(r"^rs-k2-td[\d.]+$")]
    grid = r.pivot_table(index="T", columns="td", values="tau").loc[temps, temps]
    fig = plt.figure(figsize=(6.8, 3.9))
    ax = fig.add_axes([0.10, 0.165, 0.37, 0.62])
    lo, hi = 2.1, 2.72
    for i, tt in enumerate(temps):
        for j, td in enumerate(temps):
            v = grid.loc[tt, td]
            f = (v - lo) / (hi - lo)
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc=RS_RAMP(f), ec=SURF, lw=2.5))
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=15, color="#ffffff" if f > 0.62 else INK,
                    weight="bold" if i == j else "normal")
            if i == j:
                ax.add_patch(Rectangle((j - 0.44, i - 0.44), 0.88, 0.88, fc="none", ec=INK, lw=2))
    ax.set_xlim(-0.5, 3.5)
    ax.set_ylim(3.5, -0.5)
    ax.set_xticks(range(4), [f"{t:g}" for t in temps])
    ax.set_yticks(range(4), [f"{t:g}" for t in temps])
    ax.set_xlabel("draft temperature $T_d$")
    ax.set_ylabel("target temperature $T_t$")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.text(0, 1.14, "Mean τ over 10 scenarios", transform=ax.transAxes, fontsize=14, color=INK, weight="bold")
    ax.text(0, 1.04, "RS, k = 2; outlined: $T_d = T_t$", transform=ax.transAxes, fontsize=12.5, color=INK2)

    ax2 = fig.add_axes([0.635, 0.165, 0.35, 0.62])
    d = MAIN[MAIN.tag.str.match(r"^rs-k2-td[\d.]+$") & np.isclose(MAIN["T"], 1.0)].pivot(
        index="scenario", columns="td", values="tau")[temps]
    d = d.sub(d[1.0], axis=0)
    ax2.axhspan(-0.02, 0.02, color="#efeee9", zorder=0)
    ax2.axvline(1.0, color="#c9c8c2", lw=1, zorder=0)
    hl = {ORDER[0], ORDER[-1]}
    for s in ORDER:
        if s in hl:
            continue
        ax2.plot(temps, d.loc[s], color="#bfbeb8", lw=1.6, marker="o", ms=4.5, mec=SURF, mew=0.8, zorder=2)
    for s in (ORDER[0], ORDER[-1]):
        ax2.plot(temps, d.loc[s], color=INK, lw=2.2, marker="o", ms=7, mec=SURF, mew=1.2, zorder=3)
    ax2.text(0.27, 0.004, NAME[ORDER[0]], fontsize=12.5, color=INK, va="bottom")
    ax2.text(0.37, d.loc[ORDER[-1], 0.3] - 0.004, NAME[ORDER[-1]], fontsize=12.5, color=INK, va="center")
    ax2.set_xticks(temps, [f"{t:g}" for t in temps])
    ax2.set_xlim(0.22, 1.28)
    ax2.set_ylim(-0.15, 0.03)
    ax2.set_yticks([-0.15, -0.10, -0.05, 0], ["−0.15", "−0.10", "−0.05", "0"])
    ax2.grid(axis="y")
    ax2.set_xlabel("draft temperature $T_d$")
    ax2.text(-0.24, 1.14, "Δτ vs matched draft, $T_t$ = 1", transform=ax2.transAxes, fontsize=14, color=INK,
             weight="bold")
    ax2.text(-0.24, 1.04, "one line per scenario; band = noise", transform=ax2.transAxes, fontsize=12.5,
             color=INK2)
    save(fig, "temperature")
    return grid, d


# ------------------------------------------------------------------ 3. per-position acceptance by sharpness bucket
def fig_buckets():
    pb = PB[PB.tag.isin(BASE.values()) & PB.pos.isin([1, 2])]
    wavg = lambda x: np.average(x.acc, weights=x.n)
    pooled = pb.groupby(["bucket", "pos", "ver"]).apply(wavg)
    per_sc = pb.groupby(["bucket", "pos", "ver", "scenario"]).apply(wavg)
    fig = plt.figure(figsize=(6.8, 4.1))
    ax = fig.add_axes([0.125, 0.235, 0.865, 0.645])
    groups = [(b, p) for b in ("sharp", "medium", "flat") for p in (1, 2)]
    xs = [0, 1, 2.35, 3.35, 4.7, 5.7]
    w = 0.29
    rng = np.random.default_rng(2680)
    for (b, p), x0 in zip(groups, xs):
        for j, v in enumerate(VERS):
            x = x0 + (j - 1) * (w + 0.02)
            val = pooled[(b, p, v)]
            ax.bar(x, val, width=w, color=C[v], edgecolor="none", zorder=2)
            pts = per_sc[(b, p, v)].values
            ax.scatter(x + rng.uniform(-0.075, 0.075, len(pts)), pts, s=9, color=INK, alpha=0.55, linewidth=0,
                       zorder=3)
            if b == "flat":
                ax.text(x, max(val, pts.max()) + 0.02, f"{val:.2f}"[1:], ha="center", va="bottom", fontsize=12,
                        color=INK)
    ax.set_xticks(xs, ["1st draft", "2nd draft"] * 3, fontsize=13)
    for (lab, sub), xc in zip((("Sharp", "top-1 ≥ 0.9"), ("Medium", "0.5 – 0.9"), ("Flat", "top-1 < 0.5")),
                              (0.5, 2.85, 5.2)):
        ax.text(xc, -0.15, lab, ha="center", va="top", fontsize=15, color=INK, weight="bold",
                transform=ax.get_xaxis_transform())
        ax.text(xc, -0.25, sub, ha="center", va="top", fontsize=12.5, color=INK2,
                transform=ax.get_xaxis_transform())
    ax.set_ylim(0, 1.0)
    ax.set_xlim(-0.6, 6.3)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0.25", "0.5", "0.75", "1"])
    ax.grid(axis="y")
    ax.set_ylabel("conditional acceptance $α_i$")
    h = ver_handles(marker=False) + [Line2D([], [], marker="o", ls="", ms=4, mfc=INK, mec="none", alpha=0.6,
                                            label="each scenario")]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=4, handlelength=0.9, fontsize=13,
              columnspacing=1.0)
    save(fig, "buckets")
    return pooled, per_sc


# ------------------------------------------------------------------ 4. entropy vs first-position acceptance
def fig_entropy():
    m = MAIN[MAIN.tag.isin(BASE.values())]
    e = m.merge(SH[SH.src == "to-k2"][["scenario", "T", "H_mean"]], on=["scenario", "T"])
    n_all = e.groupby("ver").size().iloc[0]
    e = e[e.H_mean < 2]
    fig = plt.figure(figsize=(6.8, 3.6))
    ax = fig.add_axes([0.105, 0.185, 0.865, 0.69])
    fits = {}
    xx = np.array([0, 0.8])
    for v in VERS:
        d = e[e.ver == v]
        b, a0 = np.polyfit(d.H_mean, d.a1, 1)
        fits[v] = (b, a0, np.corrcoef(d.H_mean, d.a1)[0, 1], len(d))
        ax.plot(xx, a0 + b * xx, color=C[v], lw=2, zorder=2, solid_capstyle="round")
    for v in VERS:
        d = e[e.ver == v]
        if v == "block":
            ax.scatter(d.H_mean, d.a1, s=70, facecolor="none", edgecolor=C[v], linewidth=1.8, zorder=4)
        else:
            ax.scatter(d.H_mean, d.a1, s=62, color=C[v], edgecolor=SURF, linewidth=1.2, zorder=3)
    ax.set_xlim(0, 0.8)
    ax.set_ylim(0.6, 1.0)
    ax.set_yticks([0.6, 0.7, 0.8, 0.9, 1.0])
    ax.grid(axis="y")
    ax.set_xlabel("mean target entropy H(p) of the cell, nats")
    ax.set_ylabel("first-draft acceptance $α_1$")
    h = [Line2D([], [], marker="o", ls="-", lw=2, color=C["to"], ms=8.5, mfc=C["to"], mec=SURF, mew=1.2,
                label=f"TO: slope {fits['to'][0]:.2f}".replace("-", "−")),
         Line2D([], [], marker="o", ls="-", lw=2, color=C["rs"], ms=8.5, mfc=C["rs"], mec=SURF, mew=1.2,
                label=f"RS: {fits['rs'][0]:.2f}".replace("-", "−")),
         Line2D([], [], marker="o", ls="-", lw=2, color=C["block"], ms=8.5, mfc="none", mec=C["block"], mew=1.8,
                label=f"Block: {fits['block'][0]:.2f} per nat".replace("-", "−"))]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=3, fontsize=13.5, handlelength=1.6,
              columnspacing=1.2)
    save(fig, "entropy")
    return fits, n_all, e


# ------------------------------------------------------------------ 5. predicted vs actual accepted length
def fig_predict():
    kk = MAIN[MAIN.tag.str.match(r"^(to-k\d|rs-k\d-tdf|block-k\d-tdf)$")].copy()
    kk["e_paper"] = kk.tau_paper - kk.tau
    kk["e_exact"] = kk.tau_exact - kk.tau
    fig = plt.figure(figsize=(6.8, 3.9))
    ax = fig.add_axes([0.125, 0.14, 0.865, 0.725])
    rng = np.random.default_rng(2680)
    ks = [2, 3, 5]
    off = {"exact": -0.30, "to": -0.10, "rs": 0.10, "block": 0.30}
    ax.axhline(0, color=MUTED, lw=1, zorder=1)
    for i, k in enumerate(ks):
        d = kk[kk.k == k]
        ax.scatter(i + off["exact"] + rng.uniform(-0.07, 0.07, len(d)), d.e_exact, s=20, color="#a9a8a2",
                   linewidth=0, alpha=0.8, zorder=2)
        for v in VERS:
            dv = d[d.ver == v]
            ax.scatter(i + off[v] + rng.uniform(-0.07, 0.07, len(dv)), dv.e_paper, s=30, color=C[v],
                       edgecolor=SURF, linewidth=0.6, zorder=3)
    worst = kk.loc[kk.e_paper.idxmin()]
    ax.annotate(f"Block, k = 5, {NAME[worst.scenario]} at $T_t$ = {worst['T']:g}:\n"
                f"formula {abs(worst.e_paper):.2f} below measured",
                xy=(2 + off["block"] - 0.03, worst.e_paper), xytext=(0.62, worst.e_paper + 0.012), fontsize=13,
                color=INK, va="center", arrowprops=dict(arrowstyle="-", color=MUTED, lw=1, shrinkB=5))
    ax.set_xticks(range(3), [f"k = {k}" for k in ks], fontsize=15, color=INK)
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(-0.25, 0.05)
    ax.set_yticks([-0.2, -0.1, 0], ["−0.2", "−0.1", "0"])
    ax.grid(axis="y")
    ax.set_ylabel("predicted τ − measured τ")
    h = [Line2D([], [], marker="o", ls="", ms=6.5, mfc="#a9a8a2", mec="none", label="exact chain (all)")] + [
        Line2D([], [], marker="o", ls="", ms=8, mfc=C[v], mec=SURF, mew=0.8, label=f"Σ∏α, {VSHORT[v]}")
        for v in VERS]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.04, 1.0), ncol=4, fontsize=13, columnspacing=0.9,
              handletextpad=0.15)
    save(fig, "predict")
    return kk


# ------------------------------------------------------------------ 6. block gain over RS on identical drafts
def fig_block_gain():
    kk = MAIN[MAIN.tag.str.match(r"^(rs-k\d-tdf|block-k\d-tdf)$")]
    gain = kk.groupby(["scenario", "k"]).apply(
        lambda d: 100 * ((d.tau_cf_block - 1).sum() / (d.tau_cf_rs - 1).sum() - 1)).unstack("k").loc[ORDER]
    y = np.arange(len(ORDER))
    fig = plt.figure(figsize=(6.8, 4.1))
    ax = fig.add_axes([0.225, 0.16, 0.765, 0.725])
    for i, s in enumerate(ORDER):
        ax.plot([gain.loc[s].min(), gain.loc[s].max()], [i, i], color="#c9c8c2", lw=1.2, zorder=1)
    for k in (2, 3, 5):
        ax.scatter(gain[k], y, s=105, color=K_RAMP[k], edgecolor=SURF, linewidth=1.5, zorder=3)
    for i, s in enumerate(ORDER):
        ax.text(gain.loc[s, 5] + 0.12, i, f"{gain.loc[s, 5]:.1f}%", va="center", ha="left", fontsize=12.5,
                color=INK)
    ax.set_yticks(y, [NAME[s] for s in ORDER], color=INK, fontsize=14)
    ax.set_ylim(len(ORDER) - 0.45, -0.55)
    ax.set_xlim(-0.08, 4.6)
    ax.set_xticks([0, 1, 2, 3, 4], ["0", "1", "2", "3", "4%"])
    ax.grid(axis="x")
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("extra accepted draft tokens, Block vs RS on identical drafts")
    h = [Line2D([], [], marker="o", ls="", ms=10, mfc=K_RAMP[k], mec=SURF, mew=1.5, label=f"k = {k}")
         for k in (2, 3, 5)]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=3, fontsize=13.5)
    save(fig, "block_gain")
    return gain


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    tau, su = fig_scenarios()
    print("order:", ORDER)
    print(tau.loc[ORDER].round(3).assign(speedup=su.round(2)))
    grid, d = fig_temperature()
    print(grid.round(3))
    print(d.round(3))
    pooled, per_sc = fig_buckets()
    print(pooled.unstack("ver").round(3))
    fits, n_all, e = fig_entropy()
    print({k: tuple(round(x, 3) for x in v) for k, v in fits.items()}, "cells total", n_all, "H max kept",
          e.H_mean.max())
    kk = fig_predict()
    print(kk.groupby(["ver", "k"])[["e_paper", "e_exact"]].agg(["min", "max"]).round(3))
    gain = fig_block_gain()
    print(gain.round(2))
