* Per-device Vth shift test on one SKY130 nfet
.lib /root/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice tt
XMN d g 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
VD d 0 1.8
VG g 0 0
.control
show XMN.msky130_fd_pr__nfet_01v8 : delvto mulu0 vth
dc VG 0 1.8 0.01
let id0 = -i(VD)
meas dc vg0 when id0=1e-6
alter @m.xmn.msky130_fd_pr__nfet_01v8[delvto] = 0.05
dc VG 0 1.8 0.01
let id1 = -i(VD)
meas dc vg1 when id1=1e-6
.endc
.end
