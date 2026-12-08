"""Device-to-device spread of aging (defect-centric model, Kaczer et al.).

Each device has N charged defects, N ~ Poisson(<dVth> / eta), and each
defect shifts Vth by an exponentially distributed amount with mean eta.
Then mean = <dVth>, variance = 2 * eta * <dVth>. eta scales as 1/area:
eta = eta_ref * (area_ref / area).
"""
import numpy as np


def eta_for(p, w_m, l_m):
    return p["eta_ref"] * p["area_ref"] / (w_m * l_m)


def sample(rng, mean, eta, size=None):
    if mean <= 0:
        return np.zeros(size) if size else 0.0
    n = rng.poisson(mean / eta, size)
    # sum of n exponentials with mean eta == Gamma(n, eta); n = 0 gives 0
    return np.where(n > 0, rng.gamma(np.maximum(n, 1), eta), 0.0)
