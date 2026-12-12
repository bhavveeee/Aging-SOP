"""Step 2 (aging): turn stress rates into per-device Vth and mobility shifts
after a given time, and re-simulate the circuit with those shifts."""
from models import bti, hci
from . import spice


def mean_shifts(stress, params, years):
    """Mean |dVth| (BTI + HCI) and mobility factor per device."""
    out = {}
    for inst, s in stress.items():
        b = params["bti"][s["kind"]]
        h = params["hci"][s["kind"]]
        dv_b = bti.dvth(b, s["bti_rate"], years, params["stress_temp_c"], s["l_m"]) if b.get("A") else 0.0
        dv_h = hci.dvth(h, s["hci_rate"], years, params["stress_temp_c"]) if h.get("A") else 0.0
        out[inst] = {"dvth_bti": dv_b, "dvth_hci": dv_h, "dvth": dv_b + dv_h,
                     "mu_factor": hci.mobility_factor(h, dv_h)}
    return out


def run_nominal(cfg, devices, shifts_by_label):
    """Fresh (label 'fresh', no shifts) and aged nominal runs in one ngspice session.

    shifts_by_label: {label: {inst: {'dvth':..,'mu_factor':..}}}
    """
    ctl = []
    by_inst = {d.inst: d for d in devices}
    for label, sh in shifts_by_label.items():
        ctl.append("reset")
        ctl += spice.alter_lines([(by_inst[i], v["dvth"], v["mu_factor"]) for i, v in sh.items()])
        ctl += spice.measure_block(cfg["analyses"], f"label={label}")
    deck = spice.deck(cfg["netlist_text"], "\n".join(ctl), pdk=cfg["pdk"], temp_c=cfg["measure_temp_c"])
    out, _ = spice.run(deck)
    rows = spice.parse_tagged(out)
    merged = {}
    for r in rows:
        merged.setdefault(r.pop("label"), {}).update({k: spice.nan_if_bad(v) for k, v in r.items()})
    return merged
