"""Figures and tables for the paper, read straight from results/.

    python paper/make_figures.py [--date 2026-12-12]

Writes paper/fig_*.pdf, paper/fig_*.png, paper/tab_*.tex and paper/numbers.json.
"""
import argparse
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(HERE), "results")
BOUNDS = [("lower", "lower bound", "#4c72b0"), ("upper", "upper bound", "#c44e52")]
plt.rcParams.update({"font.size": 8, "font.family": "serif", "axes.titlesize": 8})


def load(date, circuit, bound):
    d = os.path.join(RES, f"{date}_{circuit}_bound_{bound}")
    nom = {r["state"]: {k: float(v) for k, v in r.items() if k != "state"}
           for r in csv.DictReader(open(os.path.join(d, "nominal.csv")))}
    mc = list(csv.DictReader(open(os.path.join(d, "montecarlo.csv"))))
    mc = {k: np.array([float(r[k]) if r[k] not in ("", "nan") else np.nan for r in mc]) for k in mc[0]}
    return {"dir": d, "nom": nom, "mc": mc,
            "shifts": json.load(open(os.path.join(d, "shifts.json"))),
            "stress": json.load(open(os.path.join(d, "stress.json")))}


def mc_stats(data, metric, scale):
    f = data["mc"][f"fresh_{metric}"] * scale
    a = data["mc"][f"aged_{metric}"] * scale
    ok = np.isfinite(f) & np.isfinite(a)
    f, a = f[ok], a[ok]
    lo, hi = f.mean() - 3 * f.std(), f.mean() + 3 * f.std()
    return {"n": int(ok.sum()), "fresh_mean": f.mean(), "fresh_sd": f.std(), "aged_mean": a.mean(),
            "aged_sd": a.std(), "out3s_fresh": float(np.mean((f < lo) | (f > hi)) * 100),
            "out3s_aged": float(np.mean((a < lo) | (a > hi)) * 100),
            "sd_ratio": a.std() / f.std(), "fresh": f, "aged": a}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="2026-12-12")
    a = ap.parse_args()
    D = {(c, b): load(a.date, c, b) for c in ("inverter", "miller_opamp", "bandgap") for b, _, _ in BOUNDS}
    numbers = {}

    # Fig. 2: inverter
    fig, ax = plt.subplots(1, 2, figsize=(3.5, 1.7), constrained_layout=True)
    for b, lab, col in BOUNDS:
        sh = D[("inverter", b)]["shifts"]
        keys = [k for k in sh if k != "fresh"]
        yrs = [0] + [float(k.rstrip("y")) for k in keys]
        ax[0].plot(yrs, [0] + [sh[k]["xmp"]["dvth_bti"] * 1e3 for k in keys], "o-", ms=3, color=col, label=f"pMOS BTI, {lab}")
        ax[0].plot(yrs, [0] + [sh[k]["xmn"]["dvth_hci"] * 1e3 for k in keys], "s--", ms=3, color=col, label=f"nMOS HCI, {lab}")
        s = mc_stats(D[("inverter", b)], "tplh", 1e12)
        ax[1].hist(s["aged"], 40, alpha=0.55, color=col, label=f"10 y, {lab}")
    ax[1].hist(s["fresh"], 40, alpha=0.55, color="#8c8c8c", label="fresh")
    ax[0].set(xlabel="years at 85 C", ylabel="|dVth| (mV)")
    ax[1].set(xlabel="tPLH (ps)", ylabel="runs")
    ax[0].legend(fontsize=5.5)
    ax[1].legend(fontsize=5.5)
    for x in ax:
        x.grid(alpha=0.3)
    fig.savefig(os.path.join(HERE, "fig_inverter.pdf"))
    fig.savefig(os.path.join(HERE, "fig_inverter.png"), dpi=200)

    # Fig. 3: op-amp offset and bandgap Vref distributions
    fig, ax = plt.subplots(1, 2, figsize=(3.5, 1.7), constrained_layout=True)
    for i, (c, m, sc, xl) in enumerate([("miller_opamp", "vos", 1e3, "op-amp Vos (mV)"),
                                         ("bandgap", "vout", 1e3, "bandgap VREF (mV)")]):
        for b, lab, col in BOUNDS:
            s = mc_stats(D[(c, b)], m, sc)
            ax[i].hist(s["aged"], 40, alpha=0.5, color=col, label=f"10 y, {lab}")
        ax[i].hist(s["fresh"], 40, alpha=0.5, color="#8c8c8c", label="fresh")
        ax[i].set(xlabel=xl, ylabel="runs")
        ax[i].legend(fontsize=5.5)
        ax[i].grid(alpha=0.3)
    fig.savefig(os.path.join(HERE, "fig_opamp_bandgap.pdf"))
    fig.savefig(os.path.join(HERE, "fig_opamp_bandgap.png"), dpi=200)

    # Table: nominal fresh vs 10 years
    rows = [("inverter", "tplh", 1e12, "tPLH (ps)", "%.2f"), ("inverter", "tphl", 1e12, "tPHL (ps)", "%.2f"),
            ("inverter", "vm", 1e3, "VM (mV)", "%.1f"),
            ("miller_opamp", "vos", 1e3, "Vos (mV)", "%.3f"), ("miller_opamp", "a0", 1, "A0 (dB)", "%.2f"),
            ("miller_opamp", "ugb", 1e-6, "UGB (MHz)", "%.2f"), ("miller_opamp", "pm", 1, "PM (deg)", "%.2f"),
            ("bandgap", "vout", 1e3, "VREF (mV)", "%.1f"), ("bandgap", "tc", 1, "TC (ppm/C)", "%.1f"),
            ("bandgap", "lnreg", 1, "Line reg. (mV/V)", "%.1f")]
    names = {"inverter": "Inverter", "miller_opamp": "Op-amp", "bandgap": "Bandgap"}
    lines = []
    for c, m, sc, lab, fmt in rows:
        lo, up = D[(c, "lower")]["nom"], D[(c, "upper")]["nom"]
        fr, l10, u10 = lo["fresh"][m] * sc, lo["10y"][m] * sc, up["10y"][m] * sc
        numbers[f"nom_{c}_{m}"] = {"fresh": fr, "lower_10y": l10, "upper_10y": u10}
        lines.append(f"{names[c]} & {lab} & {fmt % fr} & {fmt % l10} & {fmt % u10} \\\\")
    open(os.path.join(HERE, "tab_nominal.tex"), "w").write("\n".join(lines) + "\n")

    # Table: Monte Carlo
    mrows = [("inverter", "tplh", 1e12, "Inv. tPLH (ps)", "%.2f"), ("miller_opamp", "vos", 1e3, "Op-amp Vos (mV)", "%.2f"),
             ("miller_opamp", "ugb", 1e-6, "Op-amp UGB (MHz)", "%.2f"),
             ("bandgap", "vout", 1e3, "BG VREF (mV)", "%.1f")]
    lines = []
    for c, m, sc, lab, fmt in mrows:
        sl, su = mc_stats(D[(c, "lower")], m, sc), mc_stats(D[(c, "upper")], m, sc)
        numbers[f"mc_{c}_{m}"] = {k: {kk: vv for kk, vv in s.items() if kk not in ("fresh", "aged")} for k, s in (("lower", sl), ("upper", su))}
        lines.append(f"{lab} & {fmt % sl['fresh_mean']} $\\pm$ {fmt % sl['fresh_sd']} & "
                     f"{fmt % sl['aged_mean']} $\\pm$ {fmt % sl['aged_sd']} & {fmt % su['aged_mean']} $\\pm$ {fmt % su['aged_sd']} & "
                     f"{sl['out3s_aged']:.1f} / {su['out3s_aged']:.1f} \\\\")
    open(os.path.join(HERE, "tab_mc.tex"), "w").write("\n".join(lines) + "\n")

    # per-device shifts at 10 y (upper/lower) for the text
    for c in ("inverter", "miller_opamp", "bandgap"):
        for b, _, _ in BOUNDS:
            numbers[f"shift10_{c}_{b}"] = {k: {kk: round(vv * 1e3, 3) if kk.startswith("dvth") else round(vv, 5)
                                              for kk, vv in v.items()} for k, v in D[(c, b)]["shifts"]["10y"].items()}
    json.dump(numbers, open(os.path.join(HERE, "numbers.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in numbers.items() if k.startswith("mc_")}, indent=1, default=float))


if __name__ == "__main__":
    main()
