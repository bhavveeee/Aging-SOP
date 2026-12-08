"""Combined figure for the inverter aging demo (both NBTI bounds)."""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.dirname(HERE)
CASES = [("samevoltage", "upper bound (same voltage)", "#c44e52"),
         ("fieldscaled", "lower bound (same oxide field)", "#4c72b0")]

fig, ax = plt.subplots(1, 4, figsize=(15, 3.4), constrained_layout=True)
for key, label, col in CASES:
    d = os.path.join(RES, f"2026-12-08_inverter_yang2022_nbti_{key}")
    sh = json.load(open(os.path.join(d, "shifts.json")))
    yrs = [0] + [float(k.rstrip("y")) for k in sh if k != "fresh"]
    dv = [0] + [sh[k]["xmp"]["dvth"] * 1e3 for k in sh if k != "fresh"]
    ax[0].plot(yrs, dv, "o-", color=col, label=label)
    nom = {r["state"]: r for r in csv.DictReader(open(os.path.join(d, "nominal.csv")))}
    order = ["fresh"] + [k for k in sh if k != "fresh"]
    ax[1].plot(yrs, [float(nom[k]["tplh"]) * 1e12 for k in order], "o-", color=col)
    ax[2].plot(yrs, [float(nom[k]["vm"]) * 1e3 for k in order], "o-", color=col)
    mc = list(csv.DictReader(open(os.path.join(d, "montecarlo.csv"))))
    a = np.array([float(r["aged_tplh"]) for r in mc]) * 1e12
    ax[3].hist(a, 40, alpha=0.55, color=col, label=f"aged 10 y, {label.split(' (')[0]}")
f = np.array([float(r["fresh_tplh"]) for r in mc]) * 1e12
ax[3].hist(f, 40, alpha=0.55, color="#8c8c8c", label="fresh")
ax[0].set(title="pMOS |dVth| (NBTI)", xlabel="years at 85 C", ylabel="mV")
ax[1].set(title="Low-to-high delay tPLH", xlabel="years", ylabel="ps")
ax[2].set(title="Switching point VM", xlabel="years", ylabel="mV")
ax[3].set(title="tPLH, 1000-run Monte Carlo", xlabel="ps", ylabel="runs")
ax[0].legend(fontsize=8)
ax[3].legend(fontsize=8)
for a_ in ax:
    a_.grid(alpha=0.3)
fig.suptitle("SKY130 inverter (W/L 2/0.15 pMOS, 1/0.15 nMOS, 1.8 V, 10 fF, 500 MHz): NBTI aging", fontsize=11)
fig.savefig(os.path.join(HERE, "inverter_aging_summary.png"), dpi=170)
