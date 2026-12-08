"""Load aging-model parameter sets (YAML) and resolve prefactors from anchors.

A literature source usually reports an anchor point (a measured shift after a
stated stress) rather than the prefactor A. Given an anchor, A is solved so
the model reproduces that point exactly.
"""
import numpy as np
import yaml

from models import bti, hci


def _bti_prefactor(b):
    a = b["anchor"]
    t = a["seconds"]
    T = a["temp_c"] + 273.15
    vref = b.get("vref", 1.0)
    rate = (a["vgs"] / vref) ** (b["gamma"] / b["n"])
    return a["dvth"] / (np.exp(-b["Ea"] / (bti.K_B * T)) * vref ** b["gamma"] * (rate * t) ** b["n"])


def _hci_prefactor(h):
    a = h["anchor"]
    rate = a["id_per_w"] * np.exp(-h["B"] / a["vds"])
    return a["dvth"] / (rate * a["seconds"]) ** h["n"]


def _numbers(x):
    """PyYAML reads 3e8 (no sign in the exponent) as a string; fix that."""
    if isinstance(x, dict):
        return {k: _numbers(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_numbers(v) for v in x]
    if isinstance(x, str):
        try:
            return float(x)
        except ValueError:
            return x
    return x


def load(path):
    with open(path) as f:
        p = _numbers(yaml.safe_load(f))
    for kind, b in p["bti"].items():
        if b.get("enabled", True) and "anchor" in b:
            b["A"] = float(_bti_prefactor(b))
        elif not b.get("enabled", True):
            b["A"] = 0.0
    for kind, h in p["hci"].items():
        if h.get("enabled", True) and "anchor" in h:
            h["A"] = float(_hci_prefactor(h))
        elif not h.get("enabled", True):
            h["A"] = 0.0
    return p
