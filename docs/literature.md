# Literature

One line per paper: citation, link, and what it gives this project. Mark papers with 130 nm-class BTI/HCI data, since those supply model constants.

Last novelty check: 7 Dec 2026 (no free ngspice aging flow for analog design, no aged gm/Id data for any open PDK found). Re-check monthly on arXiv and IEEE Xplore.

## Starting list (from HANDOFF.md)

1. E. Afacan, G. Berkol, G. Dundar, A. E. Pusane, F. Baskaya, "A deterministic aging simulator and an analog circuit sizing tool robust to aging phenomena," SMACD 2015. Notes: TODO
2. "Aging-Aware Design Methods for Reliable Analog Integrated Circuits using Operating Point-Dependent Degradation," doctoral thesis (author to be confirmed). Notes: TODO
3. UC Santa Cruz thesis, SPICE-based BTI modelling of a SKY130 D flip-flop with Synopsys MOSRA. https://escholarship.org/content/qt37z1c176/qt37z1c176.pdf Notes: TODO
4. "Extending Silicon Lifetime: A Review of Design Techniques for Reliable Integrated Circuits," arXiv:2503.21165, 2025. https://arxiv.org/abs/2503.21165 Notes: TODO
5. N. Parihar, N. Goel, S. Mukhopadhyay, S. Mahapatra, "BTI analysis tool: modeling of NBTI DC, AC stress and recovery time kinetics, nitrogen impact, and EOL estimation," IEEE Trans. Electron Devices, vol. 65, no. 2, 2018. Notes: TODO

## BTI/HCI model papers with 130 nm data (target 5 to 8)

Read in full (8 Dec 2026):

1. [Y22] Yang, Liu, Yang, Gao, Liu, "Investigation of Negative Bias Temperature Instability Effect in Nano PDSOI PMOSFET", Micromachines 13(5):808, 2022. https://www.mdpi.com/2072-666X/13/5/808 . 130 nm pMOS, tox 2 nm; gives n, Ea, C, p and an absolute anchor from one device. Source of the current NBTI model.
2. [JPL] M. White, J. B. Bernstein, "Microelectronics Reliability: Physics-of-Failure Based Modeling and Lifetime Evaluation", JPL Publication 08-5, 2008. https://nepp.nasa.gov/files/16365/08_102_4_%20JPL_White.pdf . Review: NBTI/HCI model forms and typical ranges; 0.13 um example (Table 5.1).
3. [H11] J. R. Hoff et al., "Lifetime Studies of 130nm nMOS Transistors Intended for Long-Duration, Cryogenic High-Energy Physics Experiments", FERMILAB-CONF-11-642-PPD, 2011. https://lss.fnal.gov/archive/2011/conf/fermilab-conf-11-642-ppd.pdf . 130 nm nMOS HCI lifetime vs Vds, room temperature and 77 K.
4. [H15] J. R. Hoff et al., "Cryogenic Lifetime Studies of 130 nm and 65 nm CMOS Technologies for High-Energy Physics Experiments", FERMILAB-PUB-15-078-PPD (IEEE TNS 2015). 77 K HCI only.
5. [C11] T.-B. Chan, J. Sartori, P. Gupta, R. Kumar, "On the Efficacy of NBTI Mitigation Techniques", DATE 2011. https://passat.crhc.illinois.edu/date11_cam.pdf . Reaction-diffusion NBTI calibrated to a 65 nm process.

6. [K10] B. Kaczer et al., "Origin of NBTI Variability in Deeply Scaled pFETs", IRPS 2010, DOI 10.1109/IRPS.2010.5488856. Defect-centric aging spread; eta = 4.75 mV. Used for aging variability.
7. [W07] W. Wang, V. Reddy, A. T. Krishnan, R. Vattikonda, S. Krishnan, Y. Cao, "An Integrated Modeling Paradigm of Circuit Reliability for 65nm CMOS Technology", CICC 2007, pp. 511-514. NBTI + CHC compact model constants (Table II); figures in arbitrary units.

8. [W07J] W. Wang et al., "Compact Modeling and Simulation of Circuit Reliability for 65-nm CMOS Technology", IEEE TDMR 7(4):509-517, 2007, DOI 10.1109/TDMR.2007.910130. Journal version of [W07]; same constants; CHC still only in arbitrary units.

Still wanted: absolute HCI (dVth or Idsat vs time) data for a 130-180 nm, 1.8 V nMOS with stated Vgs, Vds and temperature.
- V. Reddy et al., "Impact of negative bias temperature instability on digital circuit reliability", IRPS 2002, pp. 248-254 (130 nm).
- N. Parihar et al., IEEE TED 65(2):392-403, 2018, DOI 10.1109/TED.2017.2780083 (already in the starting list).
- C. Hu et al., "Hot-electron-induced MOSFET degradation - model, monitor, and improvement", IEEE JSSC SC-20(1):295-305, 1985.
