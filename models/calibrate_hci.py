"""Reproduce the id_per_w values in models/params/bound_*.yaml:
SKY130 nfet_01v8 (W/L = 1/0.15 um, tt, 27 C) drain current per width at VGS = VDS.

    python -m models.calibrate_hci
"""
from flow import spice

NET = """XM d g 0 0 sky130_fd_pr__nfet_01v8 W=1 L=0.15
Vd d 0 1.0
Vg g 0 1.0
"""


def main(vds_list=(1.49, 1.788)):
    ctl = []
    for v in vds_list:
        ctl += [f"alter vd dc={v}", f"alter vg dc={v}", "op",
                f'echo "{spice.TAG} v={v} id=$&i(vd)"']
    out, _ = spice.run(spice.deck(NET, "\n".join(ctl), temp_c=27))
    for r in spice.parse_tagged(out):
        print(f"VGS=VDS={r['v']} V  Id/W = {abs(float(r['id'])) / 1e-6:.1f} A/m")


if __name__ == "__main__":
    main()
