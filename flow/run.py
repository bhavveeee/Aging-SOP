"""Run the full aging analysis on one circuit.

    python -m flow.run circuits/inverter --params models/params/<set>.yaml --mc 1000

Writes results/<date>_<circuit>_<paramset>/ with stress.json, shifts.json,
nominal.csv, montecarlo.csv, settings.json and plots.
"""
import argparse
import csv
import datetime
import json
import os
import subprocess
import time

import yaml

from . import age, montecarlo, params as params_mod, spice, stress


def load_circuit(cdir):
    with open(os.path.join(cdir, "aging.yaml")) as f:
        cfg = params_mod._numbers(yaml.safe_load(f))
    with open(os.path.join(cdir, cfg["netlist"])) as f:
        cfg["netlist_text"] = f.read()
    cfg["name"] = os.path.basename(os.path.normpath(cdir))
    return cfg


def write_csv(path, rows):
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("circuit")
    ap.add_argument("--params", required=True)
    ap.add_argument("--years", type=float, nargs="+", default=[1, 5, 10])
    ap.add_argument("--mc", type=int, default=0, help="Monte Carlo runs (0 = skip)")
    ap.add_argument("--chunk", type=int, default=50, help="MC runs per ngspice session")
    ap.add_argument("--chunk-timeout", type=float, default=300, help="seconds per chunk before it is split")
    ap.add_argument("--mc-years", type=float, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4, help="parallel ngspice sessions for Monte Carlo")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)

    cfg = load_circuit(a.circuit)
    p = params_mod.load(a.params)
    pname = os.path.splitext(os.path.basename(a.params))[0]
    out = a.out or os.path.join("results", f"{datetime.date.today():%Y-%m-%d}_{cfg['name']}_{pname}")
    os.makedirs(out, exist_ok=True)
    t0 = time.time()

    devices = spice.find_devices(cfg["netlist_text"], cfg["pdk"])
    print(f"devices: {devices}")
    st = stress.extract(cfg, devices, p)
    json.dump(st, open(os.path.join(out, "stress.json"), "w"), indent=2)

    shifts = {"fresh": {d.inst: {"dvth": 0.0, "dvth_bti": 0.0, "dvth_hci": 0.0, "mu_factor": 1.0} for d in devices}}
    for y in a.years:
        shifts[f"{y:g}y"] = age.mean_shifts(st, p, y)
    json.dump(shifts, open(os.path.join(out, "shifts.json"), "w"), indent=2)

    nominal = age.run_nominal(cfg, devices, shifts)
    write_csv(os.path.join(out, "nominal.csv"), [{"state": k, **v} for k, v in nominal.items()])
    for k, v in nominal.items():
        print(k, {m: f"{x:.4g}" for m, x in v.items()})

    failed = []
    if a.mc:
        mc_sh = age.mean_shifts(st, p, a.mc_years)
        rows, failed = montecarlo.run(cfg, devices, mc_sh, p, a.mc, a.seed, chunk=a.chunk, workers=a.workers,
                                         chunk_timeout=a.chunk_timeout)
        write_csv(os.path.join(out, "montecarlo.csv"), rows)
        print(f"Monte Carlo: {a.mc - len(failed)} of {a.mc} runs completed; failed runs: {failed}")

    def ver(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()[:3]
        except Exception as e:
            return str(e)

    settings = {
        "date": datetime.datetime.now().isoformat(timespec="seconds"),
        "circuit": cfg["name"], "circuit_config": {k: v for k, v in cfg.items() if k != "netlist_text"},
        "netlist": cfg["netlist_text"], "params_file": a.params, "params_resolved": p,
        "years": a.years, "mc_runs": a.mc, "mc_failed_runs": failed if a.mc else [], "mc_years": a.mc_years, "seed": a.seed,
        "pdk_root": spice.PDK_ROOT, "ngspice": ver(["ngspice", "-v"]),
        "git_commit": ver(["git", "rev-parse", "HEAD"]), "runtime_s": round(time.time() - t0, 1),
    }
    json.dump(settings, open(os.path.join(out, "settings.json"), "w"), indent=2, default=str)
    print(f"results in {out} ({settings['runtime_s']} s)")
    return out


if __name__ == "__main__":
    main()
