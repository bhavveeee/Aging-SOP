* Bandgap reference, SKY130 1.8 V. PTAT current from Q1 (1x) / Q2 (8x) and R1,
* mirrored by MP1-MP3; VREF = VEB(Q3) + (R2/R1) * VT * ln(8).
* OTA (lvt nMOS pair, pMOS mirror load) forces V(A) = V(B).
* Resistors are ideal (no TC), so the temperature curve comes from the devices only.
.param r1val=10.8k r2val=113k
VDD vdd 0 1.8
* mirrors
XMP1 a g vdd vdd sky130_fd_pr__pfet_01v8 W=4 L=2
XMP2 b g vdd vdd sky130_fd_pr__pfet_01v8 W=4 L=2
XMP3 vref g vdd vdd sky130_fd_pr__pfet_01v8 W=4 L=2
* bipolars (collector base emitter)
XQ1 0 0 a sky130_fd_pr__pnp_05v5_W3p40L3p40
XQ2 0 0 e2 sky130_fd_pr__pnp_05v5_W3p40L3p40 m=8
XQ3 0 0 e3 sky130_fd_pr__pnp_05v5_W3p40L3p40
R1 b e2 {r1val}
R2 vref e3 {r2val}
* OTA: in+ = b (diode side), in- = a, output g
IREF vdd nbn dc 10u
XMN7 nbn nbn 0 0 sky130_fd_pr__nfet_01v8 W=2 L=2
XMN6 tl nbn 0 0 sky130_fd_pr__nfet_01v8 W=2 L=2
XMN1 d1 b tl 0 sky130_fd_pr__nfet_01v8_lvt W=4 L=1
XMN2 g a tl 0 sky130_fd_pr__nfet_01v8_lvt W=4 L=1
XMP4 d1 d1 vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=1
XMP5 g d1 vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=1
CC g vdd 2p
.nodeset v(g)=0.8
