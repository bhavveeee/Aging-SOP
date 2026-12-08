"""Bias temperature instability (BTI) threshold-voltage shift.

Power-law reaction-diffusion form (HANDOFF 6.2):

    dVth = A * exp(-Ea / (k*T)) * Vgs**gamma * t**n

Non-constant stress (switching, analog signals) is handled with an
equivalent stress time at a reference voltage Vref:

    dVth = A * exp(-Ea/kT) * Vref**gamma * (t_eq)**n
    t_eq = sum_i (Vgs_i / Vref)**(gamma/n) * dt_i      (only while Vgs_i > 0)

For a square wave this reduces to dVth_AC = dVth_DC(duty * t), the
"effective stress time" approximation; it ignores partial recovery, so it
gives an upper bound for AC stress. Vgs here is type-normalised: positive
when the device is in its stressed (on) polarity, for nMOS and pMOS alike.
"""
import numpy as np

K_B = 8.617333262e-5  # Boltzmann constant, eV/K


def stress_rate(t, vgs, gamma, n, vref=1.0):
    """Equivalent-stress-time rate (seconds of stress at Vref per second of use).

    t, vgs: one or more whole periods of a waveform (type-normalised Vgs).
    For DC stress pass t=None and vgs a scalar.
    """
    if t is None:
        v = max(float(vgs), 0.0)
        return (v / vref) ** (gamma / n)
    t = np.asarray(t, float)
    v = np.clip(np.asarray(vgs, float), 0.0, None)
    w = (v / vref) ** (gamma / n)
    span = t[-1] - t[0]
    return float(np.trapezoid(w, t) / span) if span > 0 else float(w[0])


def dvth(p, rate, years, temp_c):
    """Mean |dVth| in volts after `years` of use.

    p: dict with A, Ea, gamma, n (and optional vref).
    rate: value from stress_rate().
    """
    if rate <= 0 or p.get("A", 0) == 0:
        return 0.0
    t = years * 365.25 * 24 * 3600.0
    T = temp_c + 273.15
    vref = p.get("vref", 1.0)
    return p["A"] * np.exp(-p["Ea"] / (K_B * T)) * vref ** p["gamma"] * (rate * t) ** p["n"]
