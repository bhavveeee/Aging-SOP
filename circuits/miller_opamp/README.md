# Two-stage Miller op-amp (SKY130, 1.8 V)

pMOS input pair (XM1/XM2, 10/0.5 um), nMOS mirror load (2/1), second stage XM6 (8/1) with pMOS load XM7 (16/1), bias from a 20 uA ideal reference into XM8 (4/1), tail XM5 (8/1). Cc = 1 pF, Rz = 3 kOhm, CL = 2 pF.

Common mode 0.5 V: a pMOS pair on 1.8 V needs |Vgs| of about 1 V plus the tail's Vdsat, so at 0.9 V the tail source collapses (checked: v(tail) = 1.795 V).

Fresh (tt, 27 C): Vos 0.50 mV (systematic), A0 71.7 dB, UGB 21.7 MHz, PM 67.5 deg, Idd 119 uA.

Test bench: unity-gain DC loop through a 1 GH inductor sets the bias; the inverting input is AC-grounded through 1 F, so the AC response is open loop.
