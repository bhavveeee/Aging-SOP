* SKY130 inverter DC transfer test
.lib /root/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice tt
XMP out in vdd vdd sky130_fd_pr__pfet_01v8 W=2 L=0.15
XMN out in 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
VDD vdd 0 1.8
VIN in 0 0
.control
dc VIN 0 1.8 0.01
meas dc vm when v(out)=v(in)
.endc
.end
