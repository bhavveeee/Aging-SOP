"""Step 1 (stress): simulate the fresh circuit and record each transistor's
Vgs, Vds and Id over the stress window, then reduce them to BTI and HCI
stress rates (HANDOFF 6.1)."""
import io

import numpy as np

from models import bti, hci
from . import spice


def extract(cfg, devices, params):
    s = cfg["stress"]
    vecs = []
    for d in devices:
        vecs += [d.param("vgs"), d.param("vds"), d.param("id")]
    sizes = []
    for d in devices:
        sizes += [d.param("w"), d.param("l")]
    ctl = [
        "set wr_singlescale",
        "set wr_vecnames",
        "save " + " ".join(vecs),
        "op",
        f'echo "{spice.TAG} sizes ' + " ".join(f"{d.inst}_w=$&{d.param('w')} {d.inst}_l=$&{d.param('l')}" for d in devices) + '"',
    ]
    if s["analysis"] != "op":
        ctl.append(s["analysis"])
    ctl.append("wrdata stress.dat " + " ".join(vecs))
    deck = spice.deck(cfg["netlist_text"], "\n".join(ctl), pdk=cfg["pdk"], temp_c=s["temp_c"])
    out, files = spice.run(deck)
    sizes = spice.parse_tagged(out)[0]
    data = np.loadtxt(io.StringIO(files["stress.dat"]), skiprows=1, ndmin=2)

    if s["analysis"] == "op":
        t = None
        cols = data[0, 1:] if data.shape[1] == len(vecs) + 1 else data[0, :]
    else:
        t_all = data[:, 0]
        t0, t1 = s["window"]
        m = (t_all >= t0) & (t_all <= t1)
        t = t_all[m]
        cols = data[m, 1:]

    result = {}
    bp, hp = params["bti"], params["hci"]
    for i, d in enumerate(devices):
        d.w, d.l = sizes[f"{d.inst}_w"], sizes[f"{d.inst}_l"]
        vgs, vds, ids = (cols[..., 3 * i + k] for k in range(3))
        b = bp[d.kind]
        h = hp[d.kind]
        rb = bti.stress_rate(t, vgs if t is not None else float(vgs), b["gamma"], b["n"], b.get("vref", 1.0)) if b.get("A") else 0.0
        rh = hci.age_rate(t, ids, vds, d.w, h["B"]) if h.get("A") else 0.0
        result[d.inst] = {
            "kind": d.kind, "model": d.model, "w_m": d.w, "l_m": d.l,
            "bti_rate": rb, "hci_rate": rh,
            "vgs_mean": float(np.mean(vgs)), "vds_mean": float(np.mean(np.abs(vds))),
            "id_mean": float(np.mean(np.abs(ids))),
            "bti_duty": float(np.mean(np.asarray(vgs) > 0.1)) if t is not None else float(float(vgs) > 0.1),
        }
    return result
