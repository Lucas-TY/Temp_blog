#!/usr/bin/env python
"""Entropy summaries for the poster, from the raw step logs of the SpecAcc runs (not in this repo).

Writes data/entropy_dist.csv (target entropy of the generated tokens per scenario and T_t) and
data/entropy_accept.csv (acceptance at draft position i against the target entropy at that position).
Entropy is in bits: 0 = one certain token, 1 = two equally likely tokens.
Usage: python export_entropy.py /path/to/specacc/analysis
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, sys.argv[1])
import load  # noqa: E402  (SpecAcc step-log loader)

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = {"to": "to-k5", "rs": "rs-k5-tdf", "block": "block-k5-tdf"}
EDGES = np.array([0, 0.03, 0.15, 0.35, 0.7, 1.0, 1.5, 2.0, 3.0, 4.0, np.inf])  # bits
MIN_N = 300  # a scenario enters the scenario range of a bin only with this many tokens

dist, acc_rows = [], []
for ver, tag in RUNS.items():
    S, _ = load.drop_invalid(load.load_steps(tag))
    na, hp = S["n_acc"].astype(int), S["hp"].astype(float) / np.log(2)  # logged in nats
    scen, T = S["scenario"], np.round(S["Tt"].astype(float), 1)
    # generated tokens: the accepted draft positions and the target's own token after them
    on = np.arange(hp.shape[1])[None, :] <= na[:, None]
    dist.append(pd.DataFrame({"scenario": np.repeat(scen, on.sum(1)), "T": np.repeat(T, on.sum(1)), "H": hp[on]}))
    for i in range(1, 6):
        reach = na >= i - 1
        d = pd.DataFrame({"scenario": scen[reach], "T": T[reach], "H": hp[reach, i - 1],
                          "acc": (na[reach] >= i).astype(float)})
        d["bin"] = np.digitize(d.H, EDGES) - 1
        for (t, b), g in d.groupby(["T", "bin"]):
            per = g.groupby("scenario").acc.agg(["mean", "size"])
            per = per[per["size"] >= MIN_N]["mean"]
            acc_rows.append({"ver": ver, "T": t, "pos": i, "lo": EDGES[b], "hi": EDGES[b + 1], "n": len(g),
                             "H": g.H.mean(), "acc": g.acc.mean(), "scen_n": len(per),
                             "scen_min": per.min(), "scen_max": per.max()})

D = pd.concat(dist)
g = D.groupby(["scenario", "T"]).H
out = pd.DataFrame({"n": g.size(), "H_mean": g.mean(), "H_median": g.median(),
                    "lt0.1%": g.apply(lambda x: 100 * (x < 0.1).mean()),
                    "0.1-1%": g.apply(lambda x: 100 * ((x >= 0.1) & (x <= 1)).mean()),
                    "gt1%": g.apply(lambda x: 100 * (x > 1).mean()),
                    "gt4%": g.apply(lambda x: 100 * (x >= 4).mean())}).reset_index()
out.round(4).to_csv(os.path.join(HERE, "data", "entropy_dist.csv"), index=False)
pd.DataFrame(acc_rows).round(4).to_csv(os.path.join(HERE, "data", "entropy_accept.csv"), index=False)
