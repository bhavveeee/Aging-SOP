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

## HCI: what is known so far

Model form and constants (no absolute magnitude): [W07] W. Wang, V. Reddy, A. T. Krishnan, R. Vattikonda, S. Krishnan, Y. Cao, "An Integrated Modeling Paradigm of Circuit Reliability for 65nm CMOS Technology", IEEE CICC 2007, pp. 511-514 (read in full, copy supplied by Bhavya). Table I: dVth_CHC = (q/Cox) K2 sqrt(Qi) exp(Eox/E02) exp(-phi_it/(q lambda Em)) t^n'; Table II: K2 = 1.7e8 nm C^-0.5, E02 = 0.8 V/nm, phi_it = 3.7 eV, lambda = 7.8 nm, l = 17 nm, Em = (Vds - Vdsat)/l, Esat = 0.011 V/nm; Sec. II.B: "In CHC, the time exponential constant n' is 0.45". Mobility: mu = mu_eff/(1 + alpha Nit)^m, alpha = 5, m = 1.6, Nit = dVth Cox/q. All of [W07]'s figures are in arbitrary units, and the units of K2 and alpha are not fully specified, so [W07] gives the voltage and time dependence but not an absolute HCI shift.

Journal version checked (8 Dec 2026): [W07J] W. Wang, V. Reddy, A. T. Krishnan, R. Vattikonda, S. Krishnan, Y. Cao, "Compact Modeling and Simulation of Circuit Reliability for 65-nm CMOS Technology", IEEE TDMR 7(4):509-517, 2007, DOI 10.1109/TDMR.2007.910130 (copy supplied by Bhavya). Same Tables I-II as [W07]. Its only absolute data are NBTI shifts as a percentage of an unstated Vth (Table III: 3.5-18.4 % after 1e5 s); all CHC figures stay in arbitrary units.

Reading Table II with Nit in nm^-2 gives physically sensible numbers at the paper's own conditions (65 nm, Vgs = Vds = 1.6 V, 30 C, 1e5 s, assuming tox about 1.2 nm and Vth about 0.35 V): Nit about 2.4e11 cm^-2, dVth about 13 mV, mobility loss about 2 %. But the same constants extrapolated to 20 years at the [H11] 130 nm stress point give dVth of order volts, while [H11] measured only a 10 % gm loss there. So [W07]'s magnitude does not transfer to 130 nm and must be recalibrated. That recalibration against [H11] does not work for SKY130 either: at the [H11] stress point (Vds = 1.59 V, Vgs = 0.795 V) a SKY130 nfet_01v8 (W/L 0.64/0.15) has Vth = 0.776 V and Vdsat = 0.079 V (ngspice, tt, 27 C), i.e. it is barely on, unlike the [H11] device. HCI therefore stays off until absolute HCI data for a 130-180 nm, 1.8 V nMOS are found.

Absolute magnitude candidate: [H11] Hoff et al., FERMILAB-CONF-11-642-PPD: 130 nm, 1.5 V, tox 2.3 nm nMOS (0.64/0.13 um); stress at "VGS = VDS/2" (Sec. IV); end of life "a 10% reduction in transconductance" (Sec. III); 20 years reached at VDS <= 1.59 V at room temperature. The gm loss mixes Vth and mobility damage and the per-voltage data are only in figures, so it is not yet turned into a dVth anchor.

## Not yet sourced (switched off in the cited parameter sets)

| Item | Status | Where to look next |
| --- | --- | --- |
| PBTI (nMOS) | no data | Parihar et al. TED 2018; Wang/Cao TDMR 2007 (IEEE, needs BITS library) |
| HCI absolute magnitude (see section above) | partial: Hoff et al., FERMILAB-CONF-11-642 (2011) give 20-year life (10 % gm loss) for Vds <= 1.59 V at room temperature, 130 nm 1.5 V, tox 2.3 nm, W/L 0.64/0.13 um, but no Vgs stress condition or time-resolved dVth was extracted yet | re-read Hoff 2011 stress conditions; Hu et al. JSSC 1985; Wang TDMR 2007 |
| HCI Vds acceleration B | JPL Table 5.1 gives "HCI 16" for a 0.13 um example (equation form not legible in the PDF) | confirm equation form in JPL 08-5 Eq. 5.7 |
| AC/DC NBTI ratio (recovery) | no number; flow uses effective stress time (no recovery), an overestimate | Mahapatra group papers; Grasser/TU Wien |
