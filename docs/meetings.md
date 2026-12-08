# Meetings with Prof. Prashant Kumar

Log each meeting here the same day. Newest at the top.

## 8 Dec 2026 (WhatsApp, later the same day)

- Prof. Kumar: "I have a circuit simulated already. Just try to show me how you can do aging on my circuit. Then you may come up with another circuit which you want to work with and do the aging analysis."
- Agreed: start with a simple inverter in Cadence, run 10-year aging, then aging + Monte Carlo (1000 runs, as for mismatch) to show the shift in Vth, delay and switching point. He replied "Great".
- He approved registering the SOP with this topic. Application submitted the same evening.
- Target he set: "a short 5 page paper that could be published."

New action items:

- [ ] Get Prof. Kumar's already-simulated circuit (netlist or schematic, process, testbench, specs) and run the aging flow on it first.
- [ ] Plan the paper as a 5-page conference paper.

## 8 Dec 2026 (proposal discussion)

Discussion of the proposal.

- He asked how the aging analysis will be done, since free tools have no aging simulator.
- He asked whether it can be done in Cadence, and suggested starting with a simple inverter in Cadence.
- 10 years is a good lifetime target.
- Some foundries provide aging tools/models for simulation-based aging analysis; aging analysis can show endurance in the same way Monte Carlo is run (e.g. 1000 runs).

Agreed plan: inverter in Cadence first (10-year aging, then aging + Monte Carlo), then op-amp and bandgap, and compare Cadence results with the open-source SKY130 flow.

Open questions to ask next time:

- [ ] Which PDK does the lab have in Cadence?
- [ ] Does it include foundry aging (reliability) models?
- [ ] Does our Spectre licence include reliability/aging analysis (RelXpert or Spectre native aging)?
- [ ] Remote or lab-only access to Cadence?
- [ ] Preferred paper venue.
- [ ] How often he wants updates, and in what format.
