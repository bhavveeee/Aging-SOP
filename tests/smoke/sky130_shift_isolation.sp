* Two identical SKY130 nfets. Shift only XA (delvto, then mulu0); XB must stay unchanged.
.lib /root/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice tt
XA da g 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
XB db g 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
VDA da 0 1.8
VDB db 0 1.8
VG g 0 1.8
.control
op
print i(vda)
print i(vdb)
alter @m.xa.msky130_fd_pr__nfet_01v8[delvto] = 0.05
op
print i(vda)
print i(vdb)
alter @m.xa.msky130_fd_pr__nfet_01v8[delvto] = 0
alter @m.xa.msky130_fd_pr__nfet_01v8[mulu0] = 0.9
op
print i(vda)
print i(vdb)
.endc
.end
