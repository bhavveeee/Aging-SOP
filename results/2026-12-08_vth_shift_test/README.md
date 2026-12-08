# Per-device Vth and mobility shift in SKY130 (ngspice)

Purpose: check that the aging step can change one transistor's threshold voltage and mobility without touching the others (HANDOFF section 6.2 risk).

Settings: ngspice 42, SKY130 open_pdks 0fe599b2, corner tt, 27 C, sky130_fd_pr__nfet_01v8 W=1 L=0.15 (um), Vds = 1.8 V.
Netlists: `tests/smoke/sky130_vth_shift.sp`, `tests/smoke/sky130_shift_isolation.sp`.

Method: SKY130 devices are subcircuits wrapping a BSIM4 instance named `msky130_fd_pr__nfet_01v8`. The shift is applied with
`alter @m.<subckt instance>.msky130_fd_pr__nfet_01v8[delvto] = <volts>` (and `[mulu0] = <factor>` for mobility).
No change to the PDK files and no series gate source needed.

## Results

| Test | Value |
| --- | --- |
| Vgs at Id = 1 uA, fresh | 0.61685 V |
| Vgs at Id = 1 uA, delvto = +50 mV | 0.66718 V (shift 50.3 mV) |
| Id of XA / XB at Vgs = Vds = 1.8 V, fresh | 501.0 uA / 501.0 uA |
| delvto = +50 mV on XA only | XA 469.3 uA (-6.3 %), XB 501.0 uA (unchanged) |
| mulu0 = 0.9 on XA only | XA 480.3 uA (-4.1 %), XB 501.0 uA (unchanged) |

Conclusion: per-instance `delvto` and `mulu0` work on SKY130 subcircuit devices and only affect the targeted transistor. The aging step (flow/age.py) can use this directly. Still to check: pfet, GF180MCU devices, and that `alter` values survive a Monte Carlo loop.
