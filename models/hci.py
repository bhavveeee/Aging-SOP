"""Hot-carrier injection (HCI) threshold-voltage and mobility shift.

Takeda / Hu "age" form:

    age_rate = <(Id/W) * exp(-B / Vds)>          (time average over the stress window)
    dVth     = A * (age_rate * t * F_T)**n
    F_T      = exp(-Ea/k * (1/T - 1/T_anchor))   (Ea < 0: HCI is worse when cold)

B (Takeda voltage constant, = gamma_HCI) and Ea come from JPL Publication 08-5,
Eq. 5.7 and Table 5.1 (0.13 um example: gamma_HCI = 16, Ea = -0.2 eV).
n = 0.45 from Wang et al., CICC 2007, Sec. II.B.
A is solved from an end-of-life anchor (see models/README.md).

Mobility (optional): Wang et al. 2007, Table I:
    mu = mu0 / (1 + alpha * Nit)**m,   Nit = dVth * Cox / q   (Nit in nm^-2)
with alpha = 5, m = 1.6 (Table II).

Id and Vds are type-normalised magnitudes. Only intervals with Vds above
`vds_min` count, which avoids exp(-B/Vds) blowing up near Vds = 0, where real
HCI is negligible anyway.
"""
import numpy as np

K_B = 8.617333262e-5   # eV/K
Q = 1.602176634e-19    # C
EPS_OX = 3.453e-11     # F/m (3.9 * eps0)


def age_rate(t, ids, vds, width_m, B, vds_min=0.05):
    """HCI age accumulated per second of use (A/m per s, weighted by exp(-B/Vds))."""
    ids = np.abs(np.asarray(ids, float))
    vds = np.abs(np.asarray(vds, float))
    f = np.where(vds > vds_min, (ids / width_m) * np.exp(-B / np.maximum(vds, vds_min)), 0.0)
    if t is None:
        return float(f)
    t = np.asarray(t, float)
    span = t[-1] - t[0]
    return float(np.trapezoid(f, t) / span) if span > 0 else float(f[0])


def temp_factor(p, temp_c):
    if temp_c is None or not p.get("Ea"):
        return 1.0
    T = temp_c + 273.15
    Ta = p["anchor"]["temp_c"] + 273.15
    return float(np.exp(-p["Ea"] / K_B * (1.0 / T - 1.0 / Ta)))


def dvth(p, rate, years, temp_c=None):
    """Mean |dVth| in volts after `years`."""
    if rate <= 0 or p.get("A", 0) == 0:
        return 0.0
    t = years * 365.25 * 24 * 3600.0
    return float(p["A"] * (rate * t * temp_factor(p, temp_c)) ** p["n"])


def prefactor_from_anchor(p):
    a = p["anchor"]
    t = a["years"] * 365.25 * 24 * 3600.0
    rate = a["id_per_w"] * np.exp(-p["B"] / a["vds"])
    return a["dvth"] / (rate * t) ** p["n"]


def mobility_factor(p, dvth_hci):
    """Multiplier for mobility (mulu0) after HCI damage."""
    m = p.get("mobility")
    if not m or dvth_hci <= 0:
        return 1.0
    nit_nm2 = dvth_hci * (EPS_OX / m["tox"]) / Q * 1e-18
    return float(1.0 / (1.0 + m["alpha"] * nit_nm2) ** m["m"])
