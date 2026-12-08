# Aging-aware analog circuit design (SOP, Sem II 2026-27)

Handoff file for this repo. Read this first, whether you are me, a teammate or an AI coding assistant. It holds the full context of the project as of 8 Dec 2026.

## 1. Project at a glance

| Item | Detail |
| --- | --- |
| Student | Bhavya Agarwal (2023A3PS0332P), B.E. EEE, BITS Pilani, final semester |
| Course | Study Oriented Project (SOP), Sem II 2026-27 |
| Supervisor | Prof. Prashant Kumar, EEE, BITS Pilani |
| Duration | About 19 weeks, January to mid-May 2027 |
| Area | Microelectronics: device reliability and analog circuit design |
| Target | One research paper (conference first), plus final SOP report |

Proposed title: Aging-aware analog circuit design in open-source CMOS processes (SKY130, GF180MCU and IHP SG13G2)

## 2. Problem in plain words

Analog circuits are designed with models of new transistors. In use, transistors age:

- BTI (bias temperature instability): a gate voltage held for a long time, mainly at high temperature, slowly raises |Vth|. Strongest in pMOS (NBTI).
- HCI (hot-carrier injection): high-energy carriers near the drain get trapped in the gate oxide. Raises Vth, lowers mobility. Depends on Vds and drain current.

So an op-amp loses gain and phase margin and its offset grows, a bandgap's output drifts, and an inverter's delay and switching point shift. A circuit that passes on day one can fail after 5 to 10 years. The gm/Id design method uses curves of new transistors only.

## 3. Novelty

1. A free aging flow (BTI + HCI) that works with ngspice. The open SKY130 models have no aging model, and the only SKY130 aging study found used a licensed Synopsys tool (MOSRA) on a digital flip-flop.
2. Random variation in aging added on top of mismatch Monte Carlo, so drift comes out as a distribution.
3. gm/Id curves of aged transistors (1, 5, 10 years) for SKY130, GF180MCU and IHP SG13G2, and a comparison between them.
4. Design rules: which gm/Id regions and channel lengths age the least in each process.
5. Six circuits, each designed three ways (no margin, fixed guardband, aging-aware), compared after 10 years on pass rate, power and area.
6. A self-adjusting bias circuit that compensates aging, plus an aging monitor, laid out in SKY130.

Literature check done on 7 Dec 2026 found no free ngspice aging flow for analog design and no aged gm/Id data for any open PDK. Re-check monthly (arXiv, IEEE Xplore).

## 4. Supervisor's guidance so far (8 Dec 2026)

- Asked how the aging analysis will be done, since free tools have no aging simulator.
- Asked whether it can be done in Cadence. Suggested starting with a simple inverter in Cadence.
- Said 10 years is a good lifetime target.
- Said some foundries provide aging tools/models that do aging analysis through simulation, and that aging analysis can show endurance in the same way Monte Carlo is run for, say, 1000 runs.
- Agreed plan (my reply): start with an inverter in Cadence, run 10-year aging and aging + Monte Carlo, then move to op-amp and bandgap, and compare Cadence results with the open-source SKY130 flow.

## 5. Open questions (ask Prof. Kumar)

- [ ] Which process kit (PDK) does the lab have in Cadence?
- [ ] Does that kit include foundry aging (reliability) models?
- [ ] Does our Spectre licence include reliability/aging analysis (RelXpert or Spectre native aging)?
- [ ] Remote or lab-only access to Cadence?
- [ ] Preferred paper venue.
- [ ] How often he wants updates, and in what format.

If the lab has no aging models or no aging licence: use Cadence for schematic, simulation and layout, and do the aging step in Python (section 6.2).

## 6. Method

### 6.1 Two-step aging analysis (same idea as commercial tools)

1. Stress step: simulate the fresh circuit, record each transistor's Vgs, Vds, Id and temperature. For switching circuits, also record the fraction of time each device is under stress (duty cycle).
2. Aging step: compute each device's delta-Vth and mobility change after time t from BTI and HCI models, put the shifts back into the netlist, simulate again.
3. Aging + Monte Carlo: repeat step 2 inside a Monte Carlo loop (mismatch plus spread in aging), for example 1000 runs, to get the distribution of performance after 10 years.

### 6.2 Open-source flow (ngspice + Python)

- Models: standard published forms, constants taken from published 130 nm-class measurements. Do NOT invent constants; every constant needs a paper reference in `models/README.md`.
  - BTI: delta-Vth = A * exp(-Ea / kT) * Vgs^gamma * t^n, with n roughly 0.16 to 0.25. Duty-cycle factor for recovery under switching.
  - HCI: delta-Vth grows with Id and exponentially with Vds, time exponent roughly 0.45 to 0.5.
- Applying the shift: ngspice can shift Vth and scale mobility per device (delvto / mulu0 style instance parameters). SKY130 devices are subcircuits, so test this on one transistor first. Fallback: a small DC source in series with the gate.
- Validation: reproduce published delta-Vth vs time curves (time exponent, voltage and temperature acceleration) before using the model on circuits.
- Sensitivity: sweep model constants over a range; report conclusions that hold across the sweep, not absolute lifetimes.

### 6.3 Cadence flow (reference)

- Inverter first: fresh vs 10-year aged delay, switching threshold, rise/fall times; then aging + Monte Carlo.
- Then the same circuits as the open flow, so the two can be compared.

## 7. Work plan

| Part | What | Weeks |
| --- | --- | --- |
| 0 | Reading on BTI/HCI physics and aging-aware design; tool setup (Cadence, SKY130, GF180MCU, IHP SG13G2, ngspice) | 1-2 |
| 1a | Cadence inverter: fresh, 10-year aged, aging + Monte Carlo | 2-3 |
| 1b | Open-source aging flow, constant stress, validation; compare with Cadence inverter | 3-5 |
| 2 | Switching stress and recovery; random variation in aging | 6-7 |
| 3 | Aged gm/Id curves for 3 processes; design rules. Midsem checkpoint | 8-9 |
| 4 | Six circuits x three designs, aging + Monte Carlo | 10-13 |
| 5 | Self-adjusting bias circuit and aging monitor | 14-15 |
| 6 | Layout (Magic/KLayout), DRC, LVS, extraction, aged post-layout sim | 16-17 |
| 7 | Paper draft and submission, final SOP report | 18-19 |

Parts 0 to 4 are enough for the paper. Parts 5 and 6 can be cut down if time runs short.

Circuits for part 4: 5-transistor OTA, two-stage Miller op-amp, folded-cascode OTA, bandgap reference, LDO regulator, dynamic comparator.

Metrics: change in gain, unity-gain bandwidth, phase margin, offset, output/reference voltage over time; % of Monte Carlo samples meeting spec at 10 years; extra power and area; schematic vs layout gap.

## 8. Suggested repo layout

```
.
├── HANDOFF.md            this file
├── README.md             short public summary
├── docs/
│   ├── proposal.pdf
│   ├── literature.md     papers read, one line each + link
│   └── meetings.md       dated notes from every meeting with Prof. Kumar
├── models/
│   ├── README.md         every aging constant with its source paper
│   ├── bti.py
│   └── hci.py
├── flow/
│   ├── stress.py         fresh sim, extract operating points
│   ├── age.py            apply shifts, re-simulate
│   └── montecarlo.py     aging + mismatch runs
├── circuits/
│   ├── inverter/
│   ├── ota5t/
│   ├── miller_opamp/
│   ├── folded_cascode/
│   ├── bandgap/
│   ├── ldo/
│   └── comparator/
├── cadence/              exported netlists, Cadence results (no PDK files)
├── gmid/                 fresh and aged lookup tables, plotting scripts
├── results/              plots and CSVs, one folder per experiment
└── paper/
```

## 9. Rules for working in this repo

- No made-up numbers. Every constant, spec and result must come from a simulation in this repo or a cited paper.
- Never commit PDK files or anything under licence (Cadence, foundry kits). Open PDKs are installed with volare/open_pdks, not copied in.
- Every experiment writes its settings (PDK version, temperature, stress time, constants) next to its results.
- Log each meeting in `docs/meetings.md` the same day.
- LLM coding assistants are used to write scripts faster. Design decisions, analysis and conclusions are mine and I must be able to explain them in a viva.

## 10. First tasks

- [ ] Ask Prof. Kumar the questions in section 5.
- [ ] Get Cadence access and build the inverter testbench.
- [ ] Install SKY130 with volare and ngspice; run a fresh inverter and one transistor DC sweep.
- [ ] Test per-device Vth shift on one SKY130 transistor in ngspice (section 6.2).
- [ ] Collect 5 to 8 papers on BTI/HCI models with 130 nm data into `docs/literature.md`.

## 11. References to start with

1. E. Afacan, G. Berkol, G. Dundar, A. E. Pusane, F. Baskaya, "A deterministic aging simulator and an analog circuit sizing tool robust to aging phenomena," SMACD 2015.
2. "Aging-Aware Design Methods for Reliable Analog Integrated Circuits using Operating Point-Dependent Degradation," doctoral thesis (author to be confirmed).
3. UC Santa Cruz thesis on SPICE-based BTI modelling of a SKY130 D flip-flop with Synopsys MOSRA: https://escholarship.org/content/qt37z1c176/qt37z1c176.pdf
4. "Extending Silicon Lifetime: A Review of Design Techniques for Reliable Integrated Circuits," arXiv:2503.21165, 2025.
5. N. Parihar, N. Goel, S. Mukhopadhyay, S. Mahapatra, "BTI analysis tool: modeling of NBTI DC, AC stress and recovery time kinetics, nitrogen impact, and EOL estimation," IEEE Trans. Electron Devices, vol. 65, no. 2, 2018.
