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

## Not yet sourced (switched off in the cited parameter sets)

| Item | Status | Where to look next |
| --- | --- | --- |
| PBTI (nMOS) | no data | Parihar et al. TED 2018; Wang/Cao TDMR 2007 (IEEE, needs BITS library) |
| HCI anchor for 130 nm nMOS at room temperature | partial: Hoff et al., FERMILAB-CONF-11-642 (2011) give 20-year life (10 % gm loss) for Vds <= 1.59 V at room temperature, 130 nm 1.5 V, tox 2.3 nm, W/L 0.64/0.13 um, but no Vgs stress condition or time-resolved dVth was extracted yet | re-read Hoff 2011 stress conditions; Hu et al. JSSC 1985; Wang TDMR 2007 |
| HCI Vds acceleration B | JPL Table 5.1 gives "HCI 16" for a 0.13 um example (equation form not legible in the PDF) | confirm equation form in JPL 08-5 Eq. 5.7 |
| AC/DC NBTI ratio (recovery) | no number; flow uses effective stress time (no recovery), an overestimate | Mahapatra group papers; Grasser/TU Wien |
| Aging variability eta (Kaczer defect-centric) | no number | Kaczer et al. IRPS 2010 (IEEE, needs BITS library) |
