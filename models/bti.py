"""Bias temperature instability (BTI) threshold-voltage shift.

    dVth = A * exp(-Ea/kT) * f(V) * (L_ref/L)**p * t**n

Voltage law f(V), chosen per parameter set:
    "power":   f = V**gamma
    "exp_inv": f = exp(-C / V)          (Yang et al. 2022, Eq. 3)

Oxide scaling: constants measured on an oxide of thickness tox_ref are
applied to a device with tox_dev either at the same gate voltage
(field_scaling: false, an upper bound when tox_dev > tox_ref) or at the same
oxide field, V_eff = V * tox_ref / tox_dev (field_scaling: true).

Non-constant stress uses an equivalent stress time at Vref:
    t_eq = sum_i (f(V_i)/f(Vref))**(1/n) * dt_i     (only while V_i > 0)
For a square wave this is dVth_AC = dVth_DC(duty * t), the effective-stress-
time approximation. It ignores recovery, so it overestimates AC aging.
V is type-normalised |Vgs|: positive in the stressed polarity for n and p.
"""
import numpy as np

K_B = 8.617333262e-5  # eV/K


def _veff(p, v):
    if p.get("field_scaling"):
        return v * p["tox_ref"] / p["tox_dev"]
    return v


def f_volt(p, v, scale=True):
    v = np.asarray(v, float)
    ve = _veff(p, v) if scale else v
    if p["vlaw"] == "power":
        return np.where(v > 0, np.clip(ve, 0, None) ** p["gamma"], 0.0)
    if p["vlaw"] == "exp_inv":
        with np.errstate(divide="ignore"):
            return np.where(v > 0, np.exp(-p["C"] / np.where(ve > 0, ve, 1.0)), 0.0)
    raise ValueError(p["vlaw"])


def stress_rate(p, t, vgs):
    """Seconds of equivalent stress at Vref per second of use."""
    fref = f_volt(p, p["vref"])
    w = (f_volt(p, vgs) / fref) ** (1.0 / p["n"])
    if t is None:
        return float(w)
    t = np.asarray(t, float)
    span = t[-1] - t[0]
    return float(np.trapezoid(w, t) / span) if span > 0 else float(w[0])


def dvth(p, rate, years, temp_c, l_m):
    """Mean |dVth| in volts after `years` of use."""
    if rate <= 0 or p.get("A", 0) == 0:
        return 0.0
    t = years * 365.25 * 24 * 3600.0
    T = temp_c + 273.15
    lf = (p["l_ref"] / l_m) ** p.get("p", 0.0) if p.get("l_ref") else 1.0
    return float(p["A"] * np.exp(-p["Ea"] / (K_B * T)) * f_volt(p, p["vref"]) * lf * (rate * t) ** p["n"])


def prefactor_from_anchor(p):
    """A such that the model reproduces the anchor measurement exactly.
    The anchor was measured on the reference oxide, so no oxide scaling."""
    a = p["anchor"]
    T = a["temp_c"] + 273.15
    lf = (p["l_ref"] / a["l_m"]) ** p.get("p", 0.0) if p.get("l_ref") else 1.0
    return a["dvth"] / (np.exp(-p["Ea"] / (K_B * T)) * f_volt(p, a["vgs"], scale=False) * lf * a["seconds"] ** p["n"])
