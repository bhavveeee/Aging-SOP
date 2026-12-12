"""HCI model reproduces its anchor and behaves as cited."""
import math

from flow import params
from models import hci


def _n(name):
    return params.load(f"models/params/{name}.yaml")["hci"]["n"]


def test_anchor_reproduced():
    for name in ("bound_lower", "bound_upper"):
        h = _n(name)
        a = h["anchor"]
        rate = a["id_per_w"] * math.exp(-h["B"] / a["vds"])
        assert abs(hci.dvth(h, rate, a["years"], a["temp_c"]) - a["dvth"]) < 1e-9


def test_negative_ea_means_less_hci_when_hot():
    h = _n("bound_upper")
    assert hci.temp_factor(h, 85) < 1.0 < hci.temp_factor(h, -40)


def test_mobility_about_two_percent_at_50mV():
    h = _n("bound_upper")
    assert 0.97 < hci.mobility_factor(h, 0.05) < 0.99
