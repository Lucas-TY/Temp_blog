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
from matplotlib.patches import FancyBboxPatch, Patch

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figs")
os.makedirs(FIG, exist_ok=True)


def rd(name):
    return pd.read_csv(os.path.join(HERE, "data", name + ".csv"))


A, SH, PB, SP = rd("accept_summary"), rd("shape"), rd("position_bucket"), rd("speed")
MAIN = A[A.seed == 0]
BASE = {"to": "to-k2", "rs": "rs-k2-tdf", "block": "block-k2-tdf"}
K5 = {"to": "to-k5", "rs": "rs-k5-tdf", "block": "block-k5-tdf"}
VERS = ["to", "rs", "block"]
VNAME = {"to": "Target-only", "rs": "Rejection sampling", "block": "Block"}
VSHORT = {"to": "TO", "rs": "RS", "block": "Block"}
NAME = {"humaneval": "HumanEval", "livecodebench": "LiveCodeBench", "gsm8k": "GSM8K", "math500": "MATH-500",
        "aime": "AIME", "mmlu": "MMLU", "ceval": "C-Eval", "financeqa": "FinanceQA", "simpleqa": "SimpleQA",
        "mtbench": "MT-Bench"}

# Cohesive palette matching poster.html (colorblind-safe verifier triad + Harvard navy/slate)
C = {"to": "#2563eb", "rs": "#e05a1e", "block": "#0d9488"}
NAVY = "#0f223d"
CRIMSON = "#a51c30"
GOLD = "#f4be87"
INK, INK2, MUTED, GRID, SURF = "#161b22", "#525a66", "#87909c", "#e6e8ec", "#ffffff"
BAND = "#f5f7fa"
BUCKET = {"flat": "#23354f", "medium": "#8596ae", "sharp": "#dce2ea"}
# Deep navy-slate ramp for mean tau heatmap (harmonizes with crimson numeral & navy anchor)
TAU_RAMP = LinearSegmentedColormap.from_list(
    "tau_navy", ["#edf2f8", "#c5d9ec", "#7da7d1", "#356fa8", "#184273", "#0d2545"]
)
K_RAMP = {2: "#93dcd2", 3: "#14a896", 5: "#095e54"}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Lato", "Avenir Next", "DejaVu Sans"],
    "font.size": 15, "svg.fonttype": "path",
    "text.color": INK, "axes.labelcolor": INK2, "axes.labelsize": 14,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 13.5, "ytick.labelsize": 13.5,
    "axes.edgecolor": "#c7cbd1", "axes.linewidth": 1.0, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 5, "ytick.major.pad": 6,
    "grid.color": GRID, "grid.linewidth": 0.9, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 13.5, "legend.handletextpad": 0.4, "legend.columnspacing": 1.3,
    "savefig.transparent": True,
})

# scenario order: sharpest first (share of sharp positions at T_t = 1, target-only run)
_sh1 = SH[(SH.src == "to-k2") & np.isclose(SH["T"], 1.0)].set_index("scenario")
ORDER = list(_sh1["sharp%"].sort_values(ascending=False).index)
CATEGORY = [("Code", ["humaneval", "livecodebench"]), ("Math", ["gsm8k", "math500", "aime"]),
            ("Knowledge", ["mmlu", "ceval"]), ("QA", ["financeqa", "simpleqa"]), ("Chat", ["mtbench"])]


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".svg"))
    if os.environ.get("PREVIEW_DIR"):
        fig.savefig(os.path.join(os.environ["PREVIEW_DIR"], name + ".png"), dpi=110, transparent=False,
                    facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------ 1. scenario shape -> tau -> speed-up
def fig_scenarios():
    order, y, heads, pos = [], [], [], 0.0
    for cat, members in CATEGORY:
        members = sorted(members, key=ORDER.index)
        heads.append((cat, pos, pos + len(members) - 1))
        for s in members:
            order.append(s)
            y.append(pos)
            pos += 1
        pos += 0.50
    y = np.array(y)
    fig = plt.figure(figsize=(6.8, 5.55))
    gs = fig.add_gridspec(1, 4, width_ratios=[0.95, 1.0, 1.0, 0.95], wspace=0.14, left=0.275, right=0.985,
                          top=0.825, bottom=0.12)
    ax = fig.add_subplot(gs[0])
    left = np.zeros(len(order))
    for b in ("flat", "medium", "sharp"):
        w = _sh1.loc[order, b + "%"].values
        ax.barh(y, w, left=left, height=0.60, color=BUCKET[b], edgecolor=SURF, linewidth=1.5, zorder=2)
        left += w
    for i, s in zip(y, order):
        val = _sh1.loc[s, "sharp%"]
        ax.text(96, i, f"{val:.0f}%", ha="right", va="center", fontsize=12.5,
                color=NAVY if val >= 85 else INK, weight="bold" if s in ("humaneval", "simpleqa") else "normal",
                zorder=3)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100], ["0", "50", "100"])
    ax.get_xticklabels()[-1].set_ha("right")
    ax.set_yticks(y, [NAME[s] for s in order], color=INK, fontsize=13.5)
    ax.set_ylim(y[-1] + 0.52, -0.52)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Share (%)", fontsize=13)
    ax.legend(handles=[Patch(fc=BUCKET[b], ec="none", label=b) for b in ("flat", "medium", "sharp")],
              loc="lower right", bbox_to_anchor=(1.04, 1.0), ncol=3, fontsize=12, handlelength=0.8,
              columnspacing=0.45, handletextpad=0.3, borderaxespad=0.2)
    ax.text(1, 1.13, "Position mix", transform=ax.transAxes, fontsize=13.5, color=NAVY, weight="bold", ha="right")

    taus, axes = {}, []
    for col, (k, tags, xlim, ticks) in enumerate(((2, BASE, (2.13, 3.04), [2.2, 2.6, 3.0]),
                                                  (5, K5, (2.45, 6.15), [3, 4, 5, 6])), start=1):
        a = fig.add_subplot(gs[col], sharey=ax)
        tau = MAIN[MAIN.tag.isin(tags.values()) & np.isclose(MAIN["T"], 1.0)].pivot(index="scenario", columns="ver",
                                                                                     values="tau")
        for i, s in zip(y, order):
            r = tau.loc[s]
            a.plot([r.min(), r.max()], [i, i], color="#c2c7d0", lw=1.6, zorder=1)
        for j, v in enumerate(VERS):
            a.scatter(tau.loc[order, v], y + 0.16 * (j - 1), s=78, color=C[v], edgecolor=SURF, linewidth=1.3,
                      zorder=3)
        a.axvline(k + 1, color="#b4bac4", lw=1.1, ls="--", zorder=1)
        a.text(k + 1 - (xlim[1] - xlim[0]) * 0.03, y[-1] + 0.34, f"max {k + 1}", ha="right", va="bottom",
               fontsize=12, color=MUTED)
        a.set_xlim(*xlim)
        a.set_xticks(ticks)
        a.grid(axis="x")
        a.tick_params(labelleft=False)
        a.spines["left"].set_visible(False)
        a.text(0.5, 1.13, f"τ at k = {k}", transform=a.transAxes, fontsize=13.5, color=NAVY, weight="bold",
               ha="center")
        taus[k] = tau
        axes.append(a)
    p0, p1 = axes[0].get_position(), axes[1].get_position()
    xc = (p0.x0 + p1.x1) / 2
    fig.legend(handles=[Line2D([], [], marker="o", ls="", ms=8.5, mfc=C[v], mec=SURF, mew=1.2, label=VSHORT[v])
                        for v in VERS], loc="lower center", bbox_to_anchor=(xc, p0.y1 + 0.003), ncol=3, fontsize=12.5,
               columnspacing=1.0, handletextpad=0.05, borderaxespad=0.2)
    fig.text(xc, 0.015, "τ, tokens emitted / step", ha="center", va="bottom", fontsize=13.5, color=INK2)

    ax3 = fig.add_subplot(gs[3], sharey=ax)
    sus = {k: SP[(SP.tag == tags["rs"]) & np.isclose(SP["T"], 1.0)].set_index("scenario").speedup
           for k, tags in ((2, BASE), (5, K5))}
    for (k, su), x in zip(sus.items(), (0.24, 0.77)):
        ax3.text(x, 1.038, f"k = {k}", transform=ax3.transAxes, fontsize=12.5,
                 color=NAVY if k == 5 else INK2, weight="bold" if k == 5 else "normal", ha="center")
        for i, s in zip(y, order):
            ax3.text(x, i, f"{su[s]:.2f}×", ha="center", va="center", fontsize=12.5,
                     color=NAVY if k == 5 else INK2, weight="bold" if k == 5 else "normal",
                     transform=ax3.get_yaxis_transform(), zorder=3)
    ax3.set_xlim(0, 1)
    ax3.axis("off")
    ax3.text(0.51, 1.13, "Speed-up", transform=ax3.transAxes, fontsize=13.5, color=NAVY, weight="bold", ha="center")

    all_axes = [ax, axes[0], axes[1], ax3]
    to_fig = lambda v: fig.transFigure.inverted().transform(ax.transData.transform((0, v)))[1]
    for n, (cat, first, last) in enumerate(heads):
        if n % 2 == 1:
            for a in all_axes:
                a.axhspan(first - 0.50, last + 0.50, color=BAND, zorder=0, lw=0)
        fig.text(0.004, to_fig((first + last) / 2), cat, ha="left", va="center", fontsize=13, weight="bold",
                 color=NAVY)
        if n:
            yy = to_fig(first - 0.75)
            fig.add_artist(Line2D([0.004, 0.985], [yy, yy], color="#dfe2e8", lw=0.9))
    save(fig, "scenarios")
    return taus, sus


# ------------------------------------------------------------------ 2. draft temperature x target temperature
def fig_temperature():
    temps = [0.3, 0.6, 1.0, 1.2]
    r = MAIN[MAIN.tag.str.match(r"^rs-k2-td[\d.]+$")]
    grid = r.pivot_table(index="T", columns="td", values="tau").loc[temps, temps]
    fig = plt.figure(figsize=(6.8, 3.55))
    ax = fig.add_axes([0.10, 0.175, 0.37, 0.61])
    lo, hi = 2.08, 2.71
    for i, tt in enumerate(temps):
        for j, td in enumerate(temps):
            v = grid.loc[tt, td]
            f = np.clip((v - lo) / (hi - lo), 0, 1)
            cell = FancyBboxPatch((j - 0.455, i - 0.455), 0.91, 0.91,
                                  boxstyle="round,pad=0.0,rounding_size=0.08",
                                  fc=TAU_RAMP(f), ec=SURF, lw=1.4, zorder=2)
            ax.add_patch(cell)
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=14.5,
                    color="#ffffff" if f > 0.52 else INK,
                    weight="bold" if i == j else "normal", zorder=4)
            if i == j:
                ring = FancyBboxPatch((j - 0.425, i - 0.425), 0.85, 0.85,
                                      boxstyle="round,pad=0.0,rounding_size=0.07",
                                      fc="none", ec=GOLD, lw=2.3, zorder=3)
                ax.add_patch(ring)
    ax.set_xlim(-0.52, 3.52)
    ax.set_ylim(3.52, -0.52)
    ax.set_xticks(range(4), [f"{t:g}" for t in temps])
    ax.set_yticks(range(4), [f"{t:g}" for t in temps])
    ax.set_xlabel("draft temperature $T_d$")
    ax.set_ylabel("target temperature $T_t$")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.text(0, 1.15, "Mean τ over 10 benchmarks", transform=ax.transAxes, fontsize=13.5, color=NAVY, weight="bold")
    ax.text(0, 1.04, "RS, k = 2; gold frame: $T_d = T_t$", transform=ax.transAxes, fontsize=12.5, color=INK2)

    ax2 = fig.add_axes([0.635, 0.175, 0.35, 0.61])
    d = MAIN[MAIN.tag.str.match(r"^rs-k2-td[\d.]+$") & np.isclose(MAIN["T"], 1.0)].pivot(
        index="scenario", columns="td", values="tau")[temps]
    d = d.sub(d[1.0], axis=0)
    ax2.axhspan(-0.02, 0.02, color="#eceff4", zorder=0)
    ax2.axhline(0, color="#c2c7d0", lw=0.9, ls=":", zorder=0)
    ax2.axvline(1.0, color="#b8bec8", lw=1.1, ls="--", zorder=0)
    hl = {ORDER[0], ORDER[-1]}
    for s in ORDER:
        if s in hl:
            continue
        ax2.plot(temps, d.loc[s], color="#c4c8d0", lw=1.5, marker="o", ms=4.2, mec=SURF, mew=0.8, zorder=2)
    ax2.plot(temps, d.loc[ORDER[0]], color=NAVY, lw=2.4, marker="o", ms=7, mec=SURF, mew=1.2, zorder=3)
    ax2.plot(temps, d.loc[ORDER[-1]], color=C["rs"], lw=2.5, marker="o", ms=7.2, mec=SURF, mew=1.2, zorder=4)
    ax2.text(0.27, 0.007, NAME[ORDER[0]], fontsize=12.5, color=NAVY, weight="bold", va="bottom")
    ax2.text(0.37, d.loc[ORDER[-1], 0.3] - 0.004, NAME[ORDER[-1]], fontsize=12.5, color=C["rs"], weight="bold",
             va="center")
    ax2.set_xticks(temps, [f"{t:g}" for t in temps])
    ax2.set_xlim(0.22, 1.28)
    ax2.set_ylim(-0.15, 0.034)
    ax2.set_yticks([-0.15, -0.10, -0.05, 0], ["−0.15", "−0.10", "−0.05", "0"])
    ax2.grid(axis="y")
    ax2.set_xlabel("draft temperature $T_d$")
    ax2.text(-0.24, 1.15, "Δτ vs matched draft, $T_t$ = 1", transform=ax2.transAxes, fontsize=13.5, color=NAVY,
             weight="bold")
    ax2.text(-0.24, 1.04, "1 line/benchmark; band = ±0.02 noise", transform=ax2.transAxes, fontsize=12.5,
             color=INK2)
    save(fig, "temperature")
    return grid, d


# ------------------------------------------------------------------ 3. per-position acceptance by sharpness bucket
def fig_buckets():
    """k = 5: conditional acceptance at draft positions 1-5, by sharpness bucket of the target."""
    pb = PB[PB.tag.isin(K5.values())]
    wavg = lambda x: np.average(x.acc, weights=x.n)
    pooled = pb.groupby(["bucket", "ver", "pos"]).apply(wavg)
    k2 = PB[PB.tag.isin(BASE.values())].groupby(["bucket", "ver", "pos"]).apply(wavg)
    fig = plt.figure(figsize=(6.8, 3.5))
    gs = fig.add_gridspec(1, 3, wspace=0.09, left=0.125, right=0.935, top=0.79, bottom=0.195)
    pos = np.arange(1, 6)
    ax0 = None
    for col, (b, lab, sub) in enumerate((("sharp", "Sharp", "top-1 ≥ 0.9"), ("medium", "Medium", "0.5 – 0.9"),
                                         ("flat", "Flat", "top-1 < 0.5"))):
        ax = fig.add_subplot(gs[col], sharey=ax0)
        ax0 = ax0 or ax
        if b == "flat":
            ax.set_facecolor("#fdf6f2")
        for j, v in enumerate(VERS):
            val = pooled[(b, v)].loc[pos].values
            ax.plot(pos + 0.13 * (j - 1), val, color=C[v], lw=2.4, marker="o", ms=7.8, mec=SURF, mew=1.3, zorder=3,
                    solid_capstyle="round")
            if b == "flat":
                ax.text(5.45, val[-1], f"{val[-1]:.2f}"[1:], ha="left", va="center", fontsize=13,
                        color=C[v], weight="bold")
        if b == "flat":
            to1 = pooled[(b, "to", 1)]
            rs1 = pooled[(b, "rs", 1)]
            ax.annotate("", xy=(0.98, rs1 - 0.045), xytext=(0.98, to1 + 0.045),
                        arrowprops=dict(arrowstyle="<->", color=CRIMSON, lw=1.4), zorder=2)
            ax.text(1.16, 0.40, "6.9×", ha="left", va="center", fontsize=12.5,
                    color=CRIMSON, weight="bold")
            ax.text(1.32, to1 - 0.028, f"{to1:.2f}"[1:], ha="left", va="center",
                    fontsize=13, color=C["to"], weight="bold")
            ax.text(1.0, rs1 + 0.06, f"{rs1:.2f}"[1:], ha="center", va="bottom",
                    fontsize=13, color=C["rs"], weight="bold")
        ax.set_xlim(0.45, 5.55)
        ax.set_xticks(pos)
        ax.set_ylim(0, 1.0)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0.25", "0.5", "0.75", "1"])
        ax.grid(axis="y")
        if col:
            ax.tick_params(labelleft=False)
            ax.spines["left"].set_visible(False)
        else:
            ax.set_ylabel("conditional acceptance $α_i$")
        ax.text(0, 1.04, lab, transform=ax.transAxes, fontsize=14.5,
                color=C["rs"] if b == "flat" else NAVY, weight="bold")
        ax.text(1, 1.045, sub, transform=ax.transAxes, fontsize=12.5, color=INK2, ha="right")
    fig.text((0.125 + 0.935) / 2, 0.014, "draft position i (k = 5)", ha="center", va="bottom", fontsize=14,
             color=INK2)
    h = [Line2D([], [], marker="o", ls="-", lw=2.4, color=C[v], ms=8, mfc=C[v], mec=SURF, mew=1.3, label=VNAME[v])
         for v in VERS]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.105, 1.0), ncol=3, fontsize=13.5, handlelength=1.5,
               columnspacing=1.3)
    save(fig, "buckets")
    return pooled, k2


# ------------------------------------------------------------------ 4. entropy vs first-position acceptance
def fig_entropy():
    fig = plt.figure(figsize=(6.8, 3.35))
    gs = fig.add_gridspec(1, 2, wspace=0.08, left=0.105, right=0.985, top=0.90, bottom=0.195)

    fits, ax0, xx = {}, None, np.array([0, 0.8])
    for col, (k, tags) in enumerate(((2, BASE), (5, K5))):
        m = MAIN[MAIN.tag.isin(tags.values())]
        e = m.merge(SH[SH.src == "to-k2"][["scenario", "T", "H_mean"]], on=["scenario", "T"])
        n_all = e.groupby("ver").size().iloc[0]
        e = e[e.H_mean < 2]
        ax = fig.add_subplot(gs[col], sharey=ax0)
        ax0 = ax0 or ax
        for v in VERS:
            d = e[e.ver == v]
            b, a0 = np.polyfit(d.H_mean, d.a1, 1)
            fits[(k, v)] = (b, a0, np.corrcoef(d.H_mean, d.a1)[0, 1], len(d))
            ax.plot(xx, a0 + b * xx, color=C[v], lw=2.2, zorder=2, solid_capstyle="round")
        for v in VERS:
            d = e[e.ver == v]
            if v == "block":
                ax.scatter(d.H_mean, d.a1, s=56, facecolor="none", edgecolor=C[v], linewidth=1.7, zorder=4)
            else:
                ax.scatter(d.H_mean, d.a1, s=50, color=C[v], edgecolor=SURF, linewidth=1.1, zorder=3)
        ax.set_xlim(0, 0.8)
        ax.set_ylim(0.55, 1.0)
        ax.set_xticks([0, 0.2, 0.4, 0.6], ["0", "0.2", "0.4", "0.6"])
        ax.set_yticks([0.6, 0.7, 0.8, 0.9, 1.0])
        ax.grid(axis="y")
        if col:
            ax.tick_params(labelleft=False)
            ax.spines["left"].set_visible(False)
        else:
            ax.set_ylabel("first-draft acceptance $α_1$")
        ax.text(0, 1.035, f"k = {k}", transform=ax.transAxes, fontsize=14.5, color=NAVY, weight="bold")
        h = [Line2D([], [], marker="o", ls="-", lw=2.2, color=C[v], ms=7.2, mfc="none" if v == "block" else C[v],
                    mec=C[v] if v == "block" else SURF, mew=1.7 if v == "block" else 1.1,
                    label=f"{VSHORT[v]}  {fits[(k, v)][0]:.2f}".replace("-", "−")) for v in VERS]
        leg = ax.legend(handles=h, loc="lower left", bbox_to_anchor=(0.02, 0.02), fontsize=12.5, handlelength=1.4,
                        title="slope per nat", title_fontsize=12, labelspacing=0.22, borderaxespad=0.35,
                        frameon=True, facecolor="#f7f8fb", edgecolor="#dfe3eb", framealpha=0.94)
        leg._legend_box.align = "left"
        leg.get_title().set_color(INK2)
    fig.text((0.105 + 0.985) / 2, 0.014, "mean target entropy H(p) of the cell, nats", ha="center", va="bottom",
             fontsize=14, color=INK2)
    save(fig, "entropy")
    return fits, n_all, e


# ------------------------------------------------------------------ 5. predicted vs actual accepted length
def fig_predict():
    kk = MAIN[MAIN.tag.str.match(r"^(to-k\d|rs-k\d-tdf|block-k\d-tdf)$")].copy()
    kk["e_paper"] = kk.tau_paper - kk.tau
    kk["e_exact"] = kk.tau_exact - kk.tau
    fig = plt.figure(figsize=(6.8, 3.25))
    ax = fig.add_axes([0.125, 0.16, 0.865, 0.695])
    rng = np.random.default_rng(2680)
    ks = [2, 3, 5]
    off = {"exact": -0.30, "to": -0.10, "rs": 0.10, "block": 0.30}
    ax.axhspan(-0.024, 0.024, color="#eaf1fb", zorder=0)
    ax.axhline(0, color="#9ba3b0", lw=1.0, zorder=1)
    ax.text(-0.46, 0.032, "±0.024 exact-chain bound", fontsize=11.5, color="#35588a", weight="bold",
            va="bottom", ha="left")
    for i, k in enumerate(ks):
        d = kk[kk.k == k]
        ax.scatter(i + off["exact"] + rng.uniform(-0.07, 0.07, len(d)), d.e_exact, s=22, color="#8d95a2",
                   linewidth=0, alpha=0.82, zorder=2)
        for v in VERS:
            dv = d[d.ver == v]
            ax.scatter(i + off[v] + rng.uniform(-0.07, 0.07, len(dv)), dv.e_paper, s=34, color=C[v],
                       edgecolor=SURF, linewidth=0.7, zorder=3)
    worst = kk.loc[kk.e_paper.idxmin()]
    ax.annotate(f"Block, k = 5, {NAME[worst.scenario]} at $T_t$ = {worst['T']:g}:\n"
                f"closed form {abs(worst.e_paper):.2f} below measured",
                xy=(2 + off["block"] - 0.03, worst.e_paper), xytext=(0.30, worst.e_paper + 0.03), fontsize=12.5,
                color=INK, va="center",
                bbox=dict(boxstyle="round,pad=0.32", fc="#f7f8fb", ec="#d7dce5", lw=0.9),
                arrowprops=dict(arrowstyle="-|>", color=C["block"], lw=1.3, shrinkB=5))
    ax.set_xticks(range(3), [f"k = {k}" for k in ks], fontsize=14.5, color=NAVY, weight="bold")
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(-0.255, 0.072)
    ax.set_yticks([-0.2, -0.1, 0], ["−0.2", "−0.1", "0"])
    ax.grid(axis="y")
    ax.set_ylabel("predicted τ − measured τ")
    h = [Line2D([], [], marker="o", ls="", ms=6.5, mfc="#8d95a2", mec="none", label="exact chain (all)")] + [
        Line2D([], [], marker="o", ls="", ms=8, mfc=C[v], mec=SURF, mew=0.8, label=f"Σ∏α, {VSHORT[v]}")
        for v in VERS]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.04, 1.0), ncol=4, fontsize=13, columnspacing=0.85,
              handletextpad=0.15)
    save(fig, "predict")
    return kk


# ------------------------------------------------------------------ 6. block gain over RS on identical drafts
def fig_block_gain():
    kk = MAIN[MAIN.tag.str.match(r"^(rs-k\d-tdf|block-k\d-tdf)$")]
    gain = kk.groupby(["scenario", "k"]).apply(
        lambda d: 100 * ((d.tau_cf_block - 1).sum() / (d.tau_cf_rs - 1).sum() - 1)).unstack("k").loc[ORDER]
    y = np.arange(len(ORDER))
    fig = plt.figure(figsize=(6.8, 3.3))
    ax = fig.add_axes([0.225, 0.19, 0.765, 0.685])
    for i in range(0, len(ORDER), 2):
        ax.axhspan(i - 0.46, i + 0.46, color=BAND, zorder=0, lw=0)
    for i, s in enumerate(ORDER):
        ax.plot([gain.loc[s].min(), gain.loc[s].max()], [i, i], color="#b5d8d3", lw=2.0, zorder=1)
    for k in (2, 3, 5):
        ax.scatter(gain[k], y, s=105, color=K_RAMP[k], edgecolor=SURF, linewidth=1.5, zorder=3)
    for i, s in enumerate(ORDER):
        val = gain.loc[s, 5]
        ax.text(val + 0.13, i, f"{val:.1f}%", va="center", ha="left", fontsize=13,
                color=K_RAMP[5] if val >= 2.0 else INK2, weight="bold" if val >= 2.0 else "normal")
    ax.set_yticks(y, [NAME[s] for s in ORDER], color=INK, fontsize=13.5)
    ax.set_ylim(len(ORDER) - 0.48, -0.52)
    ax.set_xlim(-0.08, 4.65)
    ax.set_xticks([0, 1, 2, 3, 4], ["0", "1", "2", "3", "4%"])
    ax.grid(axis="x")
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("extra accepted draft tokens, Block vs RS on identical drafts")
    h = [Line2D([], [], marker="o", ls="", ms=9.5, mfc=K_RAMP[k], mec=SURF, mew=1.5, label=f"k = {k}")
         for k in (2, 3, 5)]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=3, fontsize=13.5)
    save(fig, "block_gain")
    return gain


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    taus, sus = fig_scenarios()
    print("order:", ORDER)
    for k in (2, 5):
        print(f"k = {k}, T = 1")
        print(taus[k].loc[ORDER].round(3).assign(rs_speedup=sus[k].round(2)))
    grid, d = fig_temperature()
    print(grid.round(3))
    print(d.round(3))
    pooled, k2 = fig_buckets()
    print("k = 5\n", pooled.unstack("pos").round(3))
    print("k = 2\n", k2.unstack("pos").round(3))
    fits, n_all, e = fig_entropy()
    print({k: tuple(round(x, 3) for x in v) for k, v in fits.items()}, "cells total", n_all, "H max kept",
          e.H_mean.max())
    kk = fig_predict()
    print(kk.groupby(["ver", "k"])[["e_paper", "e_exact"]].agg(["min", "max"]).round(3))
    gain = fig_block_gain()
    print(gain.round(2))
