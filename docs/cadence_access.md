# Cadence access (BITS Pilani EEE, Olab)

Server changed: Ravi Saini, 17 Dec 2026: "Use server 56 instead 51". The Olab server is now 172.20.4.56 (was 172.20.4.51, which timed out over VPN on 10 Dec).

Source: "Olab - Login Information", Ravi Kumar Saini (EEE Technical Assistant), 18 Aug 2025.
Cadence is provided through the ChipIN programme. Credentials are in that email; never put passwords in this repo.

## Start Virtuoso

From an Olab machine (campus network only; the server IP is a private campus address):

```
ssh -X <ID number>@172.20.4.56
mkdir cadence          # first time only
cd cadence
csh
source /linuxeda_new/scripts/c2scadence/cshrc
virtuoso &
```

Other tools on the same setup: lec, innovus, genus, tempus, voltus, xrun, modus.

## Remote access from off campus (VPN, mail of 9 Dec 2026)

Source: "VPN Connection Procedure", Ankit Madan, 9 Dec 2026, with two PDF manuals (Windows/Mac/Android/iOS and Ubuntu). Access is valid until 09-05-2027. Login is the BITS Wi-Fi username and password (never write it here).

On the MacBook:
1. Install FortiClient VPN (free version): fortinet.com/support/product-downloads, "FortiClient VPN" for macOS. Or log in at https://sslpilani.bits-pilani.ac.in:10443 and use Download FortiClient > Mac.
2. Open FortiClient, Configure VPN, choose SSL-VPN:
   - Connection Name: BITS
   - Remote Gateway: 103.144.92.2
   - Customize port: ticked, 10443
   - Authentication: Prompt on login (safer than Save login)
3. Connect with the Wi-Fi username and password. On the certificate warning (CN=*.bits-pilani.ac.in) click Yes/OK. macOS will also ask to allow the VPN system extension (System Settings > Privacy & Security): allow it.
4. Install XQuartz (xquartz.org) so Virtuoso windows can show on the Mac. Log out and in once after installing.
5. In the Mac Terminal, with the VPN on:
   ```
   ssh -Y <ID number>@172.20.4.56
   ```
   then the same steps as "Start Virtuoso" above (csh, source the cshrc, virtuoso &). Use -Y on macOS; -X often fails there.
6. If the Virtuoso windows are very slow over X11, ask the lab whether VNC or a remote desktop is available on the server.

### What actually works from Bangalore (tested 10 Dec 2026)

- From Indian home broadband, mobile hotspot and Cloudflare WARP, 103.144.92.2 does not answer at all (timeout on 443 and 10443; traceroute dies after Tata/VSNL Delhi). From abroad the port is open (portchecker.co).
- So: first connect Proton VPN (free), Netherlands server, protocol **WireGuard (TCP)**. IKEv2 and Stealth time out.
- The FortiClient app cannot run alongside Proton (macOS allows one app VPN at a time, so the tunnel resets). Use the open-source client instead:
  ```
  brew install openfortivpn
  sudo openfortivpn sslpilani.bits-pilani.ac.in:10443 -u <Wi-Fi ID> --trusted-cert 761aa851e258df25e1320806f5c1a3680ac3ca38de40c547c0253b764a50436d
  ```
  (cert: CN=*.bits-pilani.ac.in, Sectigo ECC DV CA). Leave that window open; "Tunnel is up and running" gives 10.10.50.x.
- Inside the tunnel the campus DNS 172.24.2.76 answers (about 700 ms round trip). The Olab server 172.20.4.56 port 22 timed out on 10 Dec: either the VPN account is not allowed into the lab subnet or the address has changed. Asked IT.
- With 700 ms latency, X11 forwarding of Virtuoso will be slow; prefer VNC if the lab offers it.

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

## Where reliability (aging) analysis is in Cadence (found 9 Dec 2026)

Professor's question: "where do we get this spectre reliability on Cadence", in ADE L, with gpdk180 on VMware.

- Spectre has a built-in aging flow called reliability analysis. It runs in three parts: fresh simulation, stress simulation (to work out how hard each transistor is stressed), then aged simulation after a chosen time such as 10 years. It can run in Spectre native mode or RelXpert mode. Forum answer from a Cadence engineer: native mode uses normal Spectre (MMSIM) tokens, no separate RelXpert licence.
- In ADE L (IC6.1.5 to 6.1.7) the reliability setup sits under the Setup menu of ADE L, with results under Results > Reliability Data. Exact menu names vary by version: check on the lab machine.
- From IC6.1.8 onwards the main place is ADE Explorer / ADE Assembler (Maestro): in the Data View pane, right click "Reliability Analyses" and create a setup, then name the fresh, stress and aged testbenches and the aging time. Outputs come from "Reliability expression" rows (type relxexpr). An ADE L state can be loaded into it with "Load Reliability Settings".
- The catch: aging only shows if the model files carry aging parameters (AgeMOS or the foundry's own reliability model). Cadence experts on the forum say gpdk045 has no reliability parameters, and with standard models "you'll see no impact of aging or stress". gpdk180 is very likely the same (to check: grep the gpdk180 model files for `agemos` or `relxpert`). Typical symptom: warning SPECTRE-16775 "Can not generate the aged model because the aged device is missing or all device age values are less than the minage value".
- Way round it: we write our own AgeMOS (or URI) parameter set, fitted to the published NBTI data we already use (Yang 2022), and add it to the model include. The RelXpert install has an example `relxpert_model.scs` that shows the syntax. Cadence's "Reliability Analysis" Rapid Adoption Kit (support.cadence.com, needs login) has a worked example.
- Fallback that works in plain ADE L today: a DC source in series with the pMOS gate as design variable dVp (equal to the aged ΔVth from our Python model), swept with Tools > Parametric Analysis. Monte Carlo on top needs ADE XL / Assembler.

Sources: Cadence community forum threads 41088, 45108, 29860, 54246, 33419; Cadence blogs "Spectre Tech Tips: Device Aging", "Virtuoso Video Diary: What's New in Reliability Setup"; white paper "Analog Reliability Analysis for Mission-Critical Applications".

Lab checks to run (on the VMware image):
```
which spectre relxpert; spectre -W
grep -ril "agemos\|relxpert\|reliability" $(dirname $(find / -name "*.scs" -path "*gpdk180*" 2>/dev/null | head -1)) | head
find / -name "relxpert_model.scs" 2>/dev/null
```
