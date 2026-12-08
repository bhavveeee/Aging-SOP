"""Hot-carrier injection (HCI) threshold-voltage and mobility shift.

Takeda/Hu "age" form (HANDOFF 6.2): degradation grows with drain current
and exponentially with Vds:

    age   = integral( (Id/W) * exp(-B / Vds) dt )
    dVth  = A_h * age**n_h
    dmu/mu = -k_mu * dVth            (mobility loss tied to the same damage)

Id and Vds are type-normalised magnitudes. Only intervals with Vds above
`vds_min` count, which avoids the exp(-B/Vds) term blowing up numerically
near Vds = 0 (where real HCI is negligible anyway).
"""
import numpy as np


def age_rate(t, ids, vds, width_m, B, vds_min=0.05):
    """HCI age accumulated per second of use (A/m * s per s)."""
    ids = np.abs(np.asarray(ids, float))
    vds = np.abs(np.asarray(vds, float))
    f = np.where(vds > vds_min, (ids / width_m) * np.exp(-B / np.maximum(vds, vds_min)), 0.0)
    if t is None:
        return float(f)
    t = np.asarray(t, float)
    span = t[-1] - t[0]
    return float(np.trapezoid(f, t) / span) if span > 0 else float(f[0])


def dvth(p, rate, years):
    """Mean |dVth| in volts after `years`."""
    if rate <= 0 or p.get("A", 0) == 0:
        return 0.0
    t = years * 365.25 * 24 * 3600.0
    return p["A"] * (rate * t) ** p["n"]


def mobility_factor(p, dvth_hci):
    """Multiplier for mobility (mulu0) after HCI damage."""
    return max(1.0 - p.get("k_mu", 0.0) * dvth_hci, 0.1)
