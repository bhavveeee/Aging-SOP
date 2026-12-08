"""Step 3: aging + Monte Carlo. Each sample draws process mismatch (PDK
mismatch models) and, independently, each device's aging shift from the
defect-centric distribution around its mean shift. Fresh and aged results
of a sample share the same mismatch draw."""
import numpy as np

from models import variability
from . import spice


def run(cfg, devices, mean_sh, params, n_runs, seed, chunk=100):
    rng = np.random.default_rng(seed)
    vp = params["variability"]
    rows = []
    for start in range(0, n_runs, chunk):
        stop = min(start + chunk, n_runs)
        ctl = [f"setseed {seed + start}"]
        for k in range(start, stop):
            ctl.append("reset")
            ctl += spice.measure_block(cfg["analyses"], f"run={k} state=fresh")
            shifts = []
            for d in devices:
                m = mean_sh[d.inst]
                eta = variability.eta_for(vp, d.w, d.l, vp["eot"][d.kind]) if vp.get("enabled") else 0.0
                dv_b = float(variability.sample(rng, m["dvth_bti"], eta)) if vp.get("enabled") else m["dvth_bti"]
                dv_h = float(variability.sample(rng, m["dvth_hci"], eta)) if vp.get("enabled") else m["dvth_hci"]
                shifts.append((d, dv_b + dv_h, m["mu_factor"]))
            ctl += spice.alter_lines(shifts)
            ctl += spice.measure_block(cfg["analyses"], f"run={k} state=aged")
        deck = spice.deck(cfg["netlist_text"], "\n".join(ctl), pdk=cfg["pdk"],
                          corner=spice.PDKS[cfg["pdk"]]["mc_corner"], temp_c=cfg["measure_temp_c"])
        out, _ = spice.run(deck)
        got = {}
        for r in spice.parse_tagged(out):
            key = (int(r.pop("run")), r.pop("state"))
            got.setdefault(key, {}).update({k: spice.nan_if_bad(v) for k, v in r.items()})
        for k in range(start, stop):
            fresh, aged = got.get((k, "fresh"), {}), got.get((k, "aged"), {})
            row = {"run": k}
            row.update({f"fresh_{n}": v for n, v in fresh.items()})
            row.update({f"aged_{n}": v for n, v in aged.items()})
            rows.append(row)
    return rows
