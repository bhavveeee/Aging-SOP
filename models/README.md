# Aging model constants

Every constant used by `bti.py`, `hci.py` and `variability.py` is listed here with its source (and where in the source). Do not invent constants. Parameter files live in `models/params/`; each file repeats the citation next to each value.

## BTI (NBTI, pMOS)

Model: `dVth = A * exp(-Ea/kT) * exp(-C/V) * (L_ref/L)^p * t^n` (Yang et al. 2022, Eqs. 2-3). A is solved from the anchor measurement.

Source [Y22]: Yang, Liu, Yang, Gao, Liu, "Investigation of Negative Bias Temperature Instability Effect in Nano PDSOI PMOSFET", *Micromachines* 13(5):808, 2022. https://www.mdpi.com/2072-666X/13/5/808 (open access, read in full).
Device: 130 nm PDSOI core pMOS, 1.2 V, tox 2 nm, W/L 0.5/0.13 um (Table 1). Stress -1.8 to -2.2 V, 100-150 C, 3000 s.

| Constant | Value | Source and location | Quote |
| --- | --- | --- | --- |
| n (time exponent) | 0.28 | [Y22] Sec. 3.2.1, Fig. 8 | "the time exponent factor n = 0.28" |
| C (voltage acceleration) | 3.42 V | [Y22] Sec. 3.2.2, Fig. 9b (W/L 0.5/0.18 um device) | "C = 3.42" |
| Ea | 0.24 eV | [Y22] Sec. 3.2.3, Fig. 10b | "the activation energy, Ea is extracted to be 0.24 eV" |
| p (length exponent) | 0.24 | [Y22] Sec. 3.2.4, Fig. 11b | "the channel length exponent factor is p = 0.24" |
| Anchor | 10.16 mV after 3000 s at VG = -2.0 V, 125 C, L = 0.13 um | [Y22] Sec. 3.1, Fig. 3 | "changed from -0.32166V to -0.33182 V, and the shift is about 10.16 mV" |
| Check | 18.7 years to 100 mV at -1.2 V, 125 C | [Y22] Abstract | model gives 19.6 years (`tests/test_bti_yang2022.py`) |

Applying [Y22] to SKY130 (pfet_01v8 toxe = 4.23 nm, from `sky130_fd_pr__pfet_01v8__tt.pm3.spice`, vs 2 nm in [Y22]) is the main assumption. Two cases bracket it:
- `yang2022_nbti_samevoltage.yaml`: same gate voltage. Ignores the thicker oxide, so it overestimates: upper bound.
- `yang2022_nbti_fieldscaled.yaml`: same oxide field, V_eff = V x 2.0/4.23. Extrapolates exp(-C/V) below the measured range: lower bound.

Supporting ranges (review, not used directly) [JPL]: M. White, J. B. Bernstein, "Microelectronics Reliability: Physics-of-Failure Based Modeling and Lifetime Evaluation", JPL Publication 08-5, 2008, https://nepp.nasa.gov/files/16365/08_102_4_%20JPL_White.pdf: NBTI n "ranges from 0.15 [to] 0.3 with a typical value of 0.25" (pp. 142-143); Ea_NBTI reported "from 0.1 eV to 0.84 eV" (p. 183). [Y22]'s n = 0.28 and Ea = 0.24 eV sit inside both ranges.

## Aging spread between devices (Kaczer defect-centric model)

Source [K10]: B. Kaczer, T. Grasser, Ph. J. Roussel, J. Franco, R. Degraeve, L.-A. Ragnarsson, E. Simoen, G. Groeseneken, H. Reisinger, "Origin of NBTI Variability in Deeply Scaled pFETs", IEEE IRPS 2010, pp. 26-32, DOI 10.1109/IRPS.2010.5488856 (read in full, copy supplied by Bhavya).
Devices: pFETs, nominal L = 70 nm, W = 90 nm, HfO2 with EOT = 0.8 nm, T = 125 C (Sec. II).

| Item | Value | Source and location | Quote |
| --- | --- | --- | --- |
| Model | defects per device ~ Poisson(N); each defect's shift ~ exponential, mean eta | [K10] Eqs. 1, 5, 6 | "a convolution of exponential distributions of uncorrelated individual charged defects Poisson-distributed in number" |
| Mean, variance | <dVth> = N eta; sigma^2 = 2 N eta^2 | [K10] Eqs. 8, 9 | |
| eta_ref | 4.75 mV | [K10] Sec. III.B, Fig. 4b | "average dVth shift per single discharge eta = 4.75+/-0.3 mV in our devices" |
| Area scaling | eta proportional to 1/(L W) | [K10] Sec. IV.C, Fig. 9 | "N and eta are respectively directly and inversely proportional to LxW" |

Scaling to SKY130 (assumption): eta = eta_ref x (EOT/0.8 nm) x (6.3e-15 m^2 / (W L)), the linear EOT factor following the charge-sheet picture (dVth per charge = q/(Cox A)). For the inverter pMOS (2 x 0.15 um, 4.23 nm): eta = 0.53 mV. The plain charge-sheet value q EOT/(eps_ox W L) = 0.065 mV is a lower bound (mode `charge_sheet`). [K10] measured eta well above the charge-sheet value in its devices ("dVth of less than 2 mV would be expected based on a simple charge sheet approximation", Sec. III.A).

## HCI (CHC, nMOS)

Model (`hci.py`): Takeda/Hu age form, `dVth = A * (<(Id/W) exp(-B/Vds)> * t * F_T)^n`, `F_T = exp(-Ea/k (1/T - 1/T_anchor))`; mobility from [W07]. Parameter sets: `bound_lower.yaml`, `bound_upper.yaml` (also carry the BTI bounds).

| Constant | Value | Source and location | Quote / note |
| --- | --- | --- | --- |
| B (= gamma_HCI) | 16 V | [JPL] Eq. 5.7 (p. 182, `lambda_HCI ~ exp(-gamma_HCI/V_D) exp(-Ea/kT)`, "Based on the empirical HCI voltage lifetime model proposed by Takeda") and Table 5.1, 0.13 um example | Table 5.1: "HCI 16 -0.2" |
| Ea | -0.2 eV | [JPL] Table 5.1; text p. 182 | "varies between -0.1 eV to -0.2 eV ... HCI becomes worse at low temperature" |
| n | 0.45 | [W07] Sec. II.B | "In CHC, the time exponential constant n' is 0.45" |
| Anchor | 50 mV after 20 years at VGS = VDS = 1.49 V | [H15] Sec. IV.C (130 nm, 1.5 V nMOS 2/0.13 um, VGS=VDS worst case; criteria 10 % Id, 10 % gm, 50 mV Vth) | "To meet the 20 year lifetime requirement ... drain voltages should be reduced to 1.49 V" |
| Room temperature use of the 77 K anchor | - | [H11] Abstract | "the difference in lifetime for room temperature operation and cryogenic operation for this process are not great" |
| Mobility | mu = mu0/(1+alpha Nit)^m, alpha = 5, m = 1.6, Nit = dVth Cox/q (nm^-2) | [W07] Tables I-II | gives about 2 % mobility loss at 50 mV in SKY130 nfet_01v8 (toxe 4.148 nm) |

Why the anchor is an upper bound on dVth at that bias: the 1.49 V limit comes from whichever of the three criteria fails first, so dVth at 20 years is at most 50 mV.

Transfer to SKY130 nfet_01v8 (W/L 1/0.15, tt, 27 C), two cases (`python -m models.calibrate_hci` reproduces Id/W):
- `bound_upper.yaml`: same absolute bias, VGS = VDS = 1.49 V, Id/W = 321.7 A/m. Ignores SKY130's longer L and thicker oxide (weaker lateral field): upper bound.
- `bound_lower.yaml`: same fraction of the nominal supply, 1.49/1.5 x 1.8 = 1.788 V, Id/W = 494.0 A/m. Assumes SKY130 is qualified to the same HCI margin at its own supply: lower bound.

Known limits: the anchor is for L = 0.13 um; longer analog devices see less HCI than the Id/W term alone predicts, so results for L >= 0.5 um are conservative. pMOS (hot-hole) HCI is off. The same defect-centric spread [K10] is applied to the HCI shift in Monte Carlo (an assumption: interface traps are also discrete).

Earlier candidates that did not work: [W07]/[W07J] absolute constants (arbitrary units; extrapolate to volts at 130 nm), and recalibrating against [H11] at VGS = VDS/2 (SKY130 nfet barely on at 0.795 V).

## Not yet sourced (switched off in the cited parameter sets)

| Item | Status | Where to look next |
| --- | --- | --- |
| PBTI (nMOS) | no data | Parihar et al. TED 2018; Wang/Cao TDMR 2007 (IEEE, needs BITS library) |
| pMOS HCI | off | hot-hole data for 130-180 nm |
| AC/DC NBTI ratio (recovery) | no number; flow uses effective stress time (no recovery), an overestimate | Mahapatra group papers; Grasser/TU Wien |
