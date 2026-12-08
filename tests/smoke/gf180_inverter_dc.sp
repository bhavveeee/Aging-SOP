* GF180MCU inverter DC test
.include /root/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /root/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical
XMP out in vdd vdd pfet_03v3 W=2u L=0.28u
XMN out in 0 0 nfet_03v3 W=1u L=0.28u
VDD vdd 0 3.3
VIN in 0 0
.control
dc VIN 0 3.3 0.01
meas dc vm when v(out)=v(in)
.endc
.end
