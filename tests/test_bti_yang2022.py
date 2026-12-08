"""Validation: the NBTI model with the Yang et al. (2022) constants must
reproduce (1) the anchor point and (2) the paper's own lifetime claim:
"about 18.7 years" to dVth = 100 mV at VG = -1.2 V, 125 C (Abstract, Sec. 3.2).

    python3 -m pytest tests/  (or)  python3 tests/test_bti_yang2022.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from flow import params  # noqa: E402
from models import bti  # noqa: E402

P = params.load(os.path.join(os.path.dirname(__file__), "..", "models/params/yang2022_nbti_samevoltage.yaml"))["bti"]["p"]
YEAR = 365.25 * 24 * 3600


def dv(vg, temp_c, seconds, l_m=1.3e-7):
    rate = bti.stress_rate(P, None, vg)
    return bti.dvth(P, rate, seconds / YEAR, temp_c, l_m)


def test_anchor():
    assert abs(dv(2.0, 125, 3000) - 0.01016) < 1e-9


def lifetime_years():
    # solve dv(1.2 V, 125 C, t) = 100 mV
    lo, hi = 1.0, 1e12
    for _ in range(200):
        mid = np.sqrt(lo * hi)
        lo, hi = (mid, hi) if dv(1.2, 125, mid) < 0.1 else (lo, mid)
    return lo / YEAR


def test_lifetime_close_to_paper():
    # Paper: about 18.7 years. Agreement within 10 % checks that n, C and the
    # anchor are read and combined the same way the authors did.
    assert abs(lifetime_years() - 18.7) / 18.7 < 0.10


if __name__ == "__main__":
    print(f"anchor: {dv(2.0, 125, 3000)*1e3:.3f} mV (paper 10.16 mV)")
    print(f"lifetime at -1.2 V, 125 C, 100 mV: {lifetime_years():.1f} years (paper: about 18.7 years)")
    test_anchor(); test_lifetime_close_to_paper(); print("PASS")
