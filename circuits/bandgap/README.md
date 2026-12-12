# Bandgap reference (SKY130, 1.8 V)

PTAT current from Q1 (1x) and Q2 (8x, sky130_fd_pr__pnp_05v5_W3p40L3p40) with R1 = 10.8 kOhm, mirrored by three pMOS (4/2 um); VREF = VEB(Q3) + (R2/R1) VT ln 8 with R2 = 113 kOhm. A five-transistor OTA (lvt nMOS pair 4/1, pMOS load 2/1, 10 uA ideal bias) forces V(A) = V(B). `.nodeset v(g)=0.8` avoids the zero-current state.

R2 was swept (100k to 120k) for the flattest curve from -40 to 125 C; 113k puts the peak near the middle. Resistors are ideal (no TC).

Fresh (tt, 27 C): VREF 1.275 V, TC 37 ppm/C (-40 to 125 C), line regulation 34 mV/V (1.62 to 1.98 V; no cascodes), Idd 32 uA.
