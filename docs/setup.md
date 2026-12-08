# Software setup

Everything is free and open source. Cadence is only used in the BITS lab, under the lab licence.

| Tool | Used for | Version tested (8 Dec 2026) | Status |
| --- | --- | --- | --- |
| ngspice | all circuit simulation | 42 | working |
| SKY130 PDK (sky130A) | process 1 | open_pdks 0fe599b2 | working: inverter DC test, switching point 0.870 V at 1.8 V |
| GF180MCU PDK (gf180mcuD) | process 2 | open_pdks 0fe599b2 | working: 3.3 V inverter DC test, switching point 1.532 V |
| IHP SG13G2 PDK | process 3 | IHP-Open-PDK commit e73adb40 | models downloaded; needs OpenVAF to compile the PSP model (.osdi) before ngspice can use it |
| OpenVAF (Reloaded) | compiles IHP Verilog-A models | | not installed yet: download blocked in the cloud sandbox |
| Xschem | schematics | 3.4.4 | installed |
| Magic | layout, extraction | 8.3.105 | installed |
| KLayout | layout, DRC, LVS | 0.28.16 | installed |
| Netgen | LVS | 1.5.133 | installed |
| Python 3 + NumPy, SciPy, pandas, Matplotlib | aging flow, Monte Carlo, plots | Python 3.13 | installed |
| Cadence Virtuoso + Spectre | reference flow, Prof. Kumar's circuit | lab version | lab only; see open questions in meetings.md |

Install on Ubuntu: `sudo scripts/setup_tools.sh`. Smoke tests: `ngspice -b tests/smoke/sky130_inverter_dc.sp`.
On Windows, use WSL2 (Ubuntu) and run the same script.
