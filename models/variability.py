"""Device-to-device spread of aging (defect-centric model).

Kaczer et al., "Origin of NBTI variability in deeply scaled pFETs", IRPS 2010:
the number of charged defects per device is Poisson-distributed (Eq. 5) and
each defect shifts Vth by an exponentially distributed amount with mean eta
(Eq. 1). Hence mean <dVth> = N*eta (Eq. 8) and variance = 2*N*eta^2
= 2*eta*<dVth> (Eq. 9).

eta for a given device:
  mode "kaczer_scaled": eta = eta_ref * (EOT/EOT_ref) * (A_ref/A).
      eta_ref = 4.75 mV measured on L = 70 nm, W = 90 nm, EOT = 0.8 nm pFETs
      (Sec. III.B, Fig. 4b). 1/area scaling: Kaczer Sec. IV.C ("N and eta
      respectively directly and inversely proportional to LxW") and Fig. 9.
      Linear EOT scaling: charge-sheet picture (dVth per charge = q/(Cox*A)).
  mode "charge_sheet": eta = q * EOT / (eps_ox * A), the plain charge-sheet
      value, without the random-dopant percolation enhancement Kaczer measured.
The two modes bracket eta for SKY130-size devices.
"""
import numpy as np

Q = 1.602176634e-19
EPS_OX = 3.9 * 8.8541878128e-12


def eta_for(p, w_m, l_m, eot_m):
    area = w_m * l_m
    if p["mode"] == "kaczer_scaled":
        return p["eta_ref"] * (eot_m / p["eot_ref"]) * (p["area_ref"] / area)
    if p["mode"] == "charge_sheet":
        return Q * eot_m / (EPS_OX * area)
    raise ValueError(p["mode"])


def sample(rng, mean, eta, size=None):
    if mean <= 0:
        return np.zeros(size) if size else 0.0
    n = rng.poisson(mean / eta, size)
    # sum of n exponentials with mean eta == Gamma(n, eta); n = 0 gives 0
    return np.where(n > 0, rng.gamma(np.maximum(n, 1), eta), 0.0)
