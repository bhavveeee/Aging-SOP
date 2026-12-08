# Cadence access (BITS Pilani EEE, Olab)

Source: "Olab - Login Information", Ravi Kumar Saini (EEE Technical Assistant), 18 Aug 2025.
Cadence is provided through the ChipIN programme. Credentials are in that email; never put passwords in this repo.

## Start Virtuoso

From an Olab machine (campus network only; the server IP is a private campus address):

```
ssh -X <ID number>@172.20.4.51
mkdir cadence          # first time only
cd cadence
csh
source /linuxeda_new/scripts/c2scadence/cshrc
virtuoso &
```

Other tools on the same setup: lec, innovus, genus, tempus, voltus, xrun, modus.

## Session 1 checklist: what can this install do for aging?

Run these in the same terminal after `source ...cshrc`, and copy the whole output into `cadence/env_check.txt`:

```
echo "== spectre =="; which spectre; spectre -W
echo "== aging/reliability tools =="; which relxpert relxpert_mos agemos 2>&1
spectre -h reliability 2>&1 | head -40
echo "== install tree =="; ls /linuxeda_new; ls /linuxeda_new/* | head -50
echo "== PDKs =="; ls -d /linuxeda_new/*/*pdk* /linuxeda_new/*pdk* 2>/dev/null
find /linuxeda_new -maxdepth 4 -iname "*gpdk*" 2>/dev/null | head
echo "== aging models in PDKs =="; find /linuxeda_new -maxdepth 6 \( -iname "*relx*" -o -iname "*aging*" -o -iname "*agemos*" -o -iname "*reliab*" \) 2>/dev/null | head -30
```

What the answers decide:
- If Spectre has a `reliability` block and a PDK with aging (agemos/RelXpert) models: Cadence gives a real foundry-style aging reference for the inverter.
- If not: use Cadence only for schematic and fresh simulation, and do aging with this repo's Python flow (HANDOFF 6.2).

Also in session 1: build the inverter testbench (see circuits/inverter) and export its netlist to `cadence/inverter/`.
