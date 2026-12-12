* Two-stage Miller op-amp, SKY130 1.8 V, pMOS input pair, nMOS mirror load.
* Common mode 0.5 V (pMOS pair needs |Vgs| ~ 1 V of headroom on 1.8 V).
* Bias: unity-gain DC feedback through a 1 GH inductor (sets the operating point);
* at AC the loop is open (inn grounded through 1 F), so AC = open-loop gain.
VDD vdd 0 1.8
IREF nb 0 dc 20u
VINP inp 0 dc 0.5 ac 1
XM8 nb nb vdd vdd sky130_fd_pr__pfet_01v8 W=4 L=1
XM5 tail nb vdd vdd sky130_fd_pr__pfet_01v8 W=8 L=1
XM1 n1 inn tail vdd sky130_fd_pr__pfet_01v8 W=10 L=0.5
XM2 n2 inp tail vdd sky130_fd_pr__pfet_01v8 W=10 L=0.5
XM3 n1 n1 0 0 sky130_fd_pr__nfet_01v8 W=2 L=1
XM4 n2 n1 0 0 sky130_fd_pr__nfet_01v8 W=2 L=1
XM6 out n2 0 0 sky130_fd_pr__nfet_01v8 W=8 L=1
XM7 out nb vdd vdd sky130_fd_pr__pfet_01v8 W=16 L=1
CC n2 x 1p
RZ x out 3k
CL out 0 2p
LFB out inn 1G
CFB inn 0 1
