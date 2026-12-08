#!/usr/bin/env bash
# Installs the open-source tools and PDKs for this project on Ubuntu 24.04.
# PDKs go to $PDK_ROOT (default /root/pdks), never into this repo.
set -euo pipefail
PDK_ROOT="${PDK_ROOT:-/root/pdks}"
OPEN_PDKS=0fe599b2afb6708d281543108caf8310912f54af   # pinned open_pdks build
REL=https://github.com/fossi-foundation/ciel-releases/releases/download

apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ngspice magic klayout netgen-lvs xschem zstd git
pip3 install -q numpy scipy pandas matplotlib PyYAML

mkdir -p "$PDK_ROOT"; tmp=$(mktemp -d)
if [ ! -d "$PDK_ROOT/sky130A/libs.ref/sky130_fd_pr" ]; then
  curl -fsSL -o "$tmp/c.tzst"  "$REL/sky130-$OPEN_PDKS/common.tar.zst"
  curl -fsSL -o "$tmp/pr.tzst" "$REL/sky130-$OPEN_PDKS/sky130_fd_pr.tar.zst"
  tar --zstd -xf "$tmp/c.tzst" -C "$PDK_ROOT"; tar --zstd -xf "$tmp/pr.tzst" -C "$PDK_ROOT"
fi
if [ ! -d "$PDK_ROOT/gf180mcuD" ]; then
  curl -fsSL -o "$tmp/g.tzst" "$REL/gf180mcu-$OPEN_PDKS/common.tar.zst"
  tar --zstd -xf "$tmp/g.tzst" -C "$PDK_ROOT"
fi
if [ ! -d "$PDK_ROOT/IHP-Open-PDK" ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/IHP-GmbH/IHP-Open-PDK "$PDK_ROOT/IHP-Open-PDK"
  git -C "$PDK_ROOT/IHP-Open-PDK" sparse-checkout set ihp-sg13g2/libs.tech ihp-sg13g2/libs.ref/sg13g2_pr
fi
rm -rf "$tmp"
cp "$PDK_ROOT/sky130A/libs.tech/ngspice/spinit" ~/.spiceinit
echo "Done. PDK_ROOT=$PDK_ROOT"
