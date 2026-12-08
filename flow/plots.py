"""Plots for one results folder: metric drift vs years, and Monte Carlo
fresh-vs-aged distributions.

    python -m flow.plots results/<folder>
"""
import csv
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

UNITS = {"vm": ("V", 1.0), "tphl": ("ps", 1e12), "tplh": ("ps", 1e12), "tfall": ("ps", 1e12), "trise": ("ps", 1e12)}
FRESH, AGED = "#4c72b0", "#dd8452"


def unit(m):
    return UNITS.get(m, ("", 1.0))


def plot_nominal(folder):
    rows = list(csv.DictReader(open(os.path.join(folder, "nominal.csv"))))
    yrs = [0.0 if r["state"] == "fresh" else float(r["state"].rstrip("y")) for r in rows]
    metrics = [k for k in rows[0] if k != "state"]
    fig, axes = plt.subplots(1, len(metrics), figsize=(3.2 * len(metrics), 3), constrained_layout=True)
    for ax, m in zip(np.atleast_1d(axes), metrics):
        u, s = unit(m)
        v = np.array([float(r[m]) for r in rows]) * s
        order = np.argsort(yrs)
        ax.plot(np.array(yrs)[order], v[order], "o-", color=AGED)
        ax.set_title(m)
        ax.set_xlabel("years")
        ax.set_ylabel(u)
        ax.grid(alpha=0.3)
    fig.savefig(os.path.join(folder, "nominal_drift.png"), dpi=150)
    plt.close(fig)


def plot_shifts(folder):
    sh = json.load(open(os.path.join(folder, "shifts.json")))
    labels = [k for k in sh if k != "fresh"]
    yrs = [float(k.rstrip("y")) for k in labels]
    fig, ax = plt.subplots(figsize=(4.5, 3), constrained_layout=True)
    for inst in sh["fresh"]:
        for part, ls in (("dvth_bti", "-"), ("dvth_hci", "--")):
            v = [sh[k][inst][part] * 1e3 for k in labels]
            if max(v) > 0:
                ax.plot(yrs, v, "o" + ls, label=f"{inst} {part[5:].upper()}")
    ax.set_xlabel("years")
    ax.set_ylabel("|dVth| (mV)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.savefig(os.path.join(folder, "dvth_vs_years.png"), dpi=150)
    plt.close(fig)


def plot_mc(folder):
    path = os.path.join(folder, "montecarlo.csv")
    if not os.path.exists(path):
        return
    rows = list(csv.DictReader(open(path)))
    metrics = [k[6:] for k in rows[0] if k.startswith("fresh_")]
    fig, axes = plt.subplots(1, len(metrics), figsize=(3.2 * len(metrics), 3), constrained_layout=True)
    summary = {}
    for ax, m in zip(np.atleast_1d(axes), metrics):
        u, s = unit(m)
        f = np.array([float(r["fresh_" + m]) for r in rows]) * s
        a = np.array([float(r["aged_" + m]) for r in rows]) * s
        f, a = f[np.isfinite(f)], a[np.isfinite(a)]
        bins = np.histogram_bin_edges(np.concatenate([f, a]), 30)
        ax.hist(f, bins, alpha=0.6, color=FRESH, label="fresh")
        ax.hist(a, bins, alpha=0.6, color=AGED, label="aged")
        ax.set_title(m)
        ax.set_xlabel(u)
        ax.legend(fontsize=8)
        summary[m] = {"unit": u, "fresh_mean": f.mean(), "fresh_sd": f.std(ddof=1),
                      "aged_mean": a.mean(), "aged_sd": a.std(ddof=1), "n": int(len(f))}
    fig.savefig(os.path.join(folder, "montecarlo_hist.png"), dpi=150)
    plt.close(fig)
    json.dump(summary, open(os.path.join(folder, "montecarlo_summary.json"), "w"), indent=2)


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        plot_nominal(folder)
        plot_shifts(folder)
        plot_mc(folder)
        print("plots written to", folder)
