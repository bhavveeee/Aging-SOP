"""Thin ngspice driver: build decks, run in batch mode, parse results."""
import math
import os
import re
import subprocess
import tempfile

PDK_ROOT = os.environ.get("PDK_ROOT", "/root/pdks")

# Process kits: how to include models and how ngspice names the inner
# BSIM device of each transistor subcircuit.
PDKS = {
    "sky130": {
        "lib": "{root}/sky130A/libs.tech/ngspice/sky130.lib.spice",
        "corner": "tt",
        "mc_corner": "tt_mm",
        "devices": {
            r"sky130_fd_pr__nfet_\w+": "n",
            r"sky130_fd_pr__pfet_\w+": "p",
        },
        "inner": "m.{inst}.m{model}",
    },
}

TAG = "@@"


class Device:
    def __init__(self, inst, model, kind, path):
        self.inst, self.model, self.kind, self.path = inst, model, kind, path
        self.w = self.l = None

    def param(self, name):
        return f"@{self.path}[{name}]"

    def __repr__(self):
        return f"Device({self.inst}, {self.kind})"


def find_devices(netlist, pdk="sky130"):
    """Transistor instances (top level) in a netlist string."""
    cfg = PDKS[pdk]
    devs = []
    for line in netlist.splitlines():
        tok = line.split()
        if not tok or not tok[0][0] in "xX":
            continue
        model = next((t for t in tok[1:] if "=" not in t and any(re.fullmatch(p, t) for p in cfg["devices"])), None)
        if model is None:
            continue
        kind = next(k for p, k in cfg["devices"].items() if re.fullmatch(p, model))
        inst = tok[0].lower()
        path = cfg["inner"].format(inst=inst, model=model.lower())
        devs.append(Device(inst, model, kind, path))
    return devs


def deck(netlist, control, pdk="sky130", corner=None, temp_c=27.0, title="* aging flow deck"):
    cfg = PDKS[pdk]
    lib = cfg["lib"].format(root=PDK_ROOT)
    corner = corner or cfg["corner"]
    return "\n".join([
        title,
        f".lib {lib} {corner}",
        f".temp {temp_c}",
        netlist.strip(),
        ".control",
        control.strip(),
        ".endc",
        ".end",
        "",
    ])


def run(deck_text, timeout=3600, workdir=None):
    """Run ngspice in batch mode; return stdout text."""
    with tempfile.TemporaryDirectory(dir=workdir) as d:
        path = os.path.join(d, "deck.sp")
        with open(path, "w") as f:
            f.write(deck_text)
        r = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, timeout=timeout, cwd=d)
        out = r.stdout + r.stderr
        extra = {}
        for name in os.listdir(d):
            if name.endswith(".dat"):
                extra[name] = open(os.path.join(d, name)).read()
    if r.returncode != 0 and TAG not in out and not extra:
        raise RuntimeError("ngspice failed:\n" + out[-3000:])
    return out, extra


def parse_tagged(out):
    """Lines '@@ key=value key=value ...' -> list of dicts (floats where possible)."""
    rows = []
    for line in out.splitlines():
        if not line.startswith(TAG):
            continue
        row = {}
        for kv in line[len(TAG):].split():
            if "=" in kv:
                k, v = kv.split("=", 1)
                try:
                    row[k] = float(v)
                except ValueError:
                    row[k] = v
        rows.append(row)
    return rows


def measure_block(analyses, label):
    """Control-language lines that run each analysis and print its measures."""
    lines = []
    for a in analyses:
        lines.append(a["cmd"])
        names = list(a["measures"])
        for name, stmt in a["measures"].items():
            lines.append(f"let {name} = 9.99e99")
            lines.append(stmt)
        lines.append(f'echo "{TAG} {label} ' + " ".join(f"{n}=$&{n}" for n in names) + '"')
        lines.append("destroy all")
    return lines


def nan_if_bad(v):
    return float("nan") if (not isinstance(v, float) or abs(v) >= 9e99) else v


def alter_lines(dev_shifts):
    """dev_shifts: list of (Device, dvth_magnitude_V, mobility_factor)."""
    lines = []
    for dev, dv, mu in dev_shifts:
        # BSIM delvto adds to vth0; pMOS vth0 is negative, so a larger |Vth| needs negative delvto.
        delvto = dv if dev.kind == "n" else -dv
        lines.append(f"alter {dev.param('delvto')} = {delvto:.6e}")
        lines.append(f"alter {dev.param('mulu0')} = {mu:.6f}")
    return lines
