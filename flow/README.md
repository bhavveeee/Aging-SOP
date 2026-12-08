# Aging flow (ngspice + Python)

Two-step aging analysis, the same idea as commercial reliability tools (HANDOFF 6.1):

1. **Stress** (`stress.py`): simulate the fresh circuit at the stress temperature, record every transistor's Vgs, Vds, Id over the stress window, reduce them to a BTI stress rate and an HCI "age" rate.
2. **Aging** (`age.py`): compute each transistor's mean dVth (BTI + HCI) and mobility loss after 1, 5, 10 years (`models/bti.py`, `models/hci.py`), apply them per device with ngspice `alter ...[delvto]` / `[mulu0]`, re-simulate.
3. **Aging + Monte Carlo** (`montecarlo.py`): each run redraws SKY130 mismatch (`tt_mm`) and each device's aging shift from the defect-centric distribution (`models/variability.py`); fresh and aged results of a run share one mismatch draw.

Run:

```
python -m flow.run circuits/inverter --params models/params/<set>.yaml --mc 1000
```

A circuit folder holds its netlist (no `.lib`, no `.control`) and `aging.yaml` (stress profile, temperatures, measurements). Results and all settings go to `results/<date>_<circuit>_<paramset>/`.

Assumptions to state in the paper:
- Stress is extracted once from the nominal (no-mismatch) fresh circuit, not re-extracted per Monte Carlo sample.
- Non-DC BTI stress uses the equivalent-stress-time approximation (no explicit recovery), an upper bound for AC stress until a recovery model is added (part 2).
- Shifts are applied once at the end of life (no feedback of aging on the stress itself during the lifetime).

`models/params/PLACEHOLDER_code_test.yaml` only exercises the code. Its numbers are not from literature and must never be reported.
