# Inverter aging demo: SKY130, 10 years, aging + 1000-run Monte Carlo

8 Dec 2026. Free flow only (ngspice + Python). Raw results, settings and per-run CSVs:
[upper bound](../2026-12-08_inverter_yang2022_nbti_samevoltage/), [lower bound](../2026-12-08_inverter_yang2022_nbti_fieldscaled/).

![summary](inverter_aging_summary.png)

## Set-up

- Circuit: SKY130 inverter, pMOS W/L 2/0.15 um, nMOS 1/0.15 um, 1.8 V, 10 fF load (`circuits/inverter/`).
- Use profile (my assumption, to confirm with Prof. Kumar): input toggles at 500 MHz, 50 % duty, at 85 C, for 10 years. Performance is measured at 27 C.
- Aging: NBTI in the pMOS only. Constants (n = 0.28, Ea = 0.24 eV, C = 3.42 V, p = 0.24, anchor 10.16 mV after 3000 s at -2.0 V, 125 C) all come from one measured 130 nm pMOS: Yang et al., *Micromachines* 13(5):808, 2022. The model reproduces that paper's anchor exactly and its lifetime claim (18.7 years) within 5 % (19.6 years).
- SKY130's pMOS oxide (4.23 nm) is about twice the measured device's (2 nm), so the result is given as two bounds: same gate voltage (upper) and same oxide field (lower).
- Monte Carlo: 1000 runs. Each run draws SKY130 mismatch (`tt_mm`) and, independently, the pMOS aging shift from the defect-centric distribution of Kaczer et al., IRPS 2010 (mean shift per trapped charge scaled to this pMOS: 0.53 mV). Fresh and aged results of a run share the same mismatch draw.

## Results (10 years)

| | Fresh | Aged, lower bound | Aged, upper bound |
| --- | --- | --- | --- |
| pMOS \|dVth\| | 0 | 9.3 mV | 77.1 mV |
| tPLH (output rising), nominal | 43.28 ps | 43.72 ps (+1.0 %) | 47.31 ps (+9.3 %) |
| Output rise time, nominal | 60.97 ps | 61.61 ps (+1.0 %) | 66.96 ps (+9.8 %) |
| Switching point VM, nominal | 869.8 mV | 866.8 mV (-3.0 mV) | 844.0 mV (-25.8 mV) |
| tPHL (output falling), nominal | 35.99 ps | 35.98 ps | 35.92 ps (no change) |
| pMOS aging spread (sd between devices) | 0 | 3.1 mV | 9.0 mV |
| tPLH, Monte Carlo mean +/- sd | 43.31 +/- 1.01 ps | 43.75 +/- 1.03 ps | 47.34 +/- 1.25 ps |
| Rise time, Monte Carlo mean +/- sd | 61.04 +/- 1.43 ps | 61.67 +/- 1.48 ps | 67.01 +/- 1.88 ps |
| VM, Monte Carlo mean +/- sd | 870.4 +/- 9.3 mV | 867.4 +/- 9.4 mV | 844.7 +/- 9.7 mV |

## What it shows

1. Only the pMOS ages here: it is the device under negative gate bias whenever the input is low (52 % of the time). So only the transitions the pMOS drives get slower (output rising), and the falling edge is unchanged.
2. A weaker pMOS pulls the switching point down (VM moves toward ground).
3. Half of the 10-year shift already appears in the first year (t^0.28 time law), as reported for NBTI.
4. In the upper-bound case the whole tPLH distribution moves by about 4 sd of the fresh mismatch spread: aging is larger than mismatch. In the lower-bound case it moves by about 0.4 sd.
5. Aging also widens the spread, because identical transistors age by different amounts: in the upper-bound case the sd of tPLH grows from 1.01 ps to 1.25 ps (+24 %) and of the rise time from 1.43 to 1.88 ps (+31 %). A fixed guardband sized on fresh mismatch alone would miss this.
6. The gap between the two bounds (9 mV vs 77 mV) is the biggest uncertainty, and it comes from not having NBTI data measured on SKY130's own 4.2 nm oxide.

## Limits (state these when presenting)

- No HCI and no PBTI yet: no usable absolute constants found so far (see `models/README.md`). For an inverter HCI only acts during the short transitions.
- The aging spread uses Kaczer's eta (measured on 0.8 nm EOT, 70 x 90 nm devices) scaled to SKY130 by EOT and area; a plain charge-sheet estimate would give a smaller spread.
- Switching stress uses the effective-stress-time rule (no recovery while the pMOS is off), which overestimates AC aging.
- Stress is taken from the nominal circuit and applied once at the end of life.
- Constants come from a 130 nm PDSOI device, not SKY130 bulk; hence the two bounds.

## Next

Find SKY130-relevant or thicker-oxide NBTI data to narrow the bounds; add HCI once an absolute cited anchor is found; then run the same flow on Prof. Kumar's circuit.
