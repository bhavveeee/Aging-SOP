# Meetings with Prof. Prashant Kumar

Log each meeting here the same day. Newest at the top.

## 17 Dec 2026 (email, Ravi Saini, Prof. Kumar in CC)

- Ravi sir: "Use server 56 instead 51". Olab server is now 172.20.4.56; updated docs/cadence_access.md.
- [ ] Test over VPN: ssh -Y 2023A3PS0332P@172.20.4.56. If login fails, reply asking for the username and password.

## 13-14 Dec 2026 (WhatsApp)

- Told him everything except the Cadence part is done. The Olab account has expired.
- Prof. Kumar: for the Olab account, mail Ravi Kumar Saini (ravi.saini@pilani.bits-pilani.ac.in) and keep him in CC.
- Replied on 14 Dec: "Sure sir, mailing him".

New action items:

- [x] Mailed Ravi sir on 16 Dec for a new Olab account in my ID, Prof. Kumar in CC; also asked about VPN access. Waiting for reply.

## 9 Dec 2026 (WhatsApp)

Sent update 1 (inverter aging demo PDF).

- Prof. Kumar asked whether the inverter was done in Cadence. Replied: no, ngspice with open SKY130 models and Python for the aging step; the Cadence inverter on Olab is next, for comparison.
- Prof. Kumar: "Basically in memristors we have endurance and retentivity. So basically these are done with tcad tools and on devices. In circuits aging is the best way. Other analysis involves HCI, BTI etc."
- Takeaway: device-level reliability (memristor endurance and retention) is done with TCAD and measurements on devices; at circuit level, aging analysis is the right approach, and it should cover HCI as well as BTI. HCI is still missing from the flow, so it moves up in priority.
- To check: whether his already-simulated circuit involves memristors.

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

## 9 Dec 2026 (WhatsApp, later)

- Professor uses gpdk180 on a VMware Cadence install, not SKY130.
- His ask: how to do aging on an inverter schematic in Cadence, from the ADE L window, "just like we have Monte Carlo we can have reliability analysis as well". "If this can be figured out then it's great."
- His own circuit is shared only on campus (January).
- Call planned for 10 Dec. Findings and steps: docs/cadence_access.md, section "Where reliability (aging) analysis is in Cadence".
