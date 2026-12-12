"""Step 3: aging + Monte Carlo. Each sample draws process mismatch (PDK
mismatch models) and, independently, each device's aging shift from the
defect-centric distribution around its mean shift. Fresh and aged results
of a sample share the same mismatch draw.

Runs are done in chunks (one ngspice session each), several chunks in
parallel. A chunk that exceeds its time limit (a mismatch sample ngspice
cannot converge) is split into smaller chunks; a single run that still times
out is recorded as failed (empty values) and counted in the summary.
"""
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from models import variability
from . import spice


def _block(cfg, devices, mean_sh, params, start, stop, seed, analyses):
    rng = np.random.default_rng([seed, start, stop])
    vp = params["variability"]
    ctl = [f"setseed {seed + start}"]
    for k in range(start, stop):
        ctl.append("reset")
        ctl += spice.measure_block(analyses, f"run={k} state=fresh")
        shifts = []
        for d in devices:
            m = mean_sh[d.inst]
            if vp.get("enabled"):
                eta = variability.eta_for(vp, d.w, d.l, vp["eot"][d.kind])
                dv = float(variability.sample(rng, m["dvth_bti"], eta)) + float(variability.sample(rng, m["dvth_hci"], eta))
            else:
                dv = m["dvth_bti"] + m["dvth_hci"]
            shifts.append((d, dv, m["mu_factor"]))
        ctl += spice.alter_lines(shifts)
        ctl += spice.measure_block(analyses, f"run={k} state=aged")
    return spice.deck(cfg["netlist_text"], "\n".join(ctl), pdk=cfg["pdk"],
                      corner=spice.PDKS[cfg["pdk"]]["mc_corner"], temp_c=cfg["measure_temp_c"])


def _run_block(args):
    cfg, devices, mean_sh, params, start, stop, seed, analyses, timeout = args
    try:
        out, _ = spice.run(_block(cfg, devices, mean_sh, params, start, stop, seed, analyses), timeout=timeout)
    except (subprocess.TimeoutExpired, RuntimeError):
        n = stop - start
        if n == 1:
            return {}, [start]
        step = max(1, n // 10)
        got, failed = {}, []
        for s in range(start, stop, step):
            g, f = _run_block((cfg, devices, mean_sh, params, s, min(s + step, stop), seed, analyses,
                               max(60, timeout * step / n * 2)))
            got.update(g)
            failed += f
        return got, failed
    got = {}
    for r in spice.parse_tagged(out):
        key = (int(r.pop("run")), r.pop("state"))
        got.setdefault(key, {}).update({k: spice.nan_if_bad(v) for k, v in r.items()})
    return got, []


def run(cfg, devices, mean_sh, params, n_runs, seed, chunk=50, workers=4, chunk_timeout=300):
    analyses = cfg.get("mc_analyses", cfg["analyses"])
    jobs = [(cfg, devices, mean_sh, params, s, min(s + chunk, n_runs), seed, analyses, chunk_timeout)
            for s in range(0, n_runs, chunk)]
    got, failed = {}, []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for g, f in ex.map(_run_block, jobs):
            got.update(g)
            failed += f
    rows = []
    for k in range(n_runs):
        fresh, aged = got.get((k, "fresh"), {}), got.get((k, "aged"), {})
        row = {"run": k, "failed": int(k in failed)}
        row.update({f"fresh_{n}": v for n, v in fresh.items()})
        row.update({f"aged_{n}": v for n, v in aged.items()})
        rows.append(row)
    return rows, failed
