# Aging-aware analog circuit design in open-source CMOS processes

Study Oriented Project (SOP), Sem II 2026-27, EEE, BITS Pilani.
Supervisor: Prof. Prashant Kumar.

Analog circuits are usually designed with models of fresh transistors. Over years of use, BTI and HCI shift transistor threshold voltage and mobility, so gain, phase margin, offset and reference voltages drift. This project builds a free aging flow (BTI + HCI) on ngspice, produces aged gm/Id data for SKY130, GF180MCU and IHP SG13G2, and uses it to compare aging-aware designs of common analog blocks against unmargined and fixed-guardband designs at a 10-year lifetime. Cadence results are used as a reference.

Start with [HANDOFF.md](HANDOFF.md) for the full context, method and plan.

## Layout

| Folder | Contents |
| --- | --- |
| `docs/` | proposal, literature notes, meeting log |
| `models/` | BTI and HCI models; every constant cited in `models/README.md` |
| `flow/` | stress extraction, aging step, aging + Monte Carlo |
| `circuits/` | one folder per circuit (inverter, OTAs, op-amp, bandgap, LDO, comparator) |
| `cadence/` | exported netlists and Cadence results (no PDK or licensed files) |
| `gmid/` | fresh and aged gm/Id lookup tables and plotting scripts |
| `results/` | plots and CSVs, one folder per experiment, with its settings |
| `paper/` | paper draft |

## Rules

- No made-up numbers: every constant, spec and result comes from a simulation in this repo or a cited paper.
- Never commit PDK files or licensed material. Install open PDKs with volare/open_pdks.
- Each experiment saves its settings (PDK version, temperature, stress time, constants) next to its results.
