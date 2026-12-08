# Aging model constants

Every constant used in `bti.py` and `hci.py` must be listed here with its source paper (and figure/table). Do not invent constants. Where a paper gives a range, record the range; the sensitivity sweep uses it.

## BTI

Form: delta-Vth = A * exp(-Ea / kT) * Vgs^gamma * t^n, with a duty-cycle factor for recovery under switching.

| Constant | Meaning | Value or range | Device / node | Source |
| --- | --- | --- | --- | --- |
| A | prefactor | TODO | | |
| Ea | activation energy | TODO | | |
| gamma | voltage exponent | TODO | | |
| n | time exponent | TODO (handoff expects roughly 0.16 to 0.25; confirm from source) | | |
| duty-cycle factor | AC/recovery reduction | TODO | | |

## HCI

Form: delta-Vth grows with Id and exponentially with Vds; time exponent roughly 0.45 to 0.5 (confirm from source).

| Constant | Meaning | Value or range | Device / node | Source |
| --- | --- | --- | --- | --- |
| TODO | | | | |

## Validation targets

Published delta-Vth vs time curves the models must reproduce before use on circuits (time exponent, voltage and temperature acceleration):

- TODO
