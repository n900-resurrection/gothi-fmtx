#!/bin/bash
# Package gothi-fmtx: make -C apps/gothi-fmtx deb
# Output: /project/build/deb/gothi-fmtx_<VERSION>-<REV>_armel.deb
set -euo pipefail
PROJ=/project
. "$PROJ/scripts/debpack.sh"

PKG=gothi-fmtx
VERSION="${VERSION:-0.3.0}"
OUT="$PROJ/build/out/gothi-fmtx-$VERSION"
STAGE="$PROJ/build/deb/stage-$PKG"
[ -f "$OUT/module/fmtx/module.json" ] || { echo "Missing build output in $OUT, run build.sh first (make build)"; exit 1; }

rm -rf "$STAGE"
mkdir -p "$STAGE/opt/gothi/modules"
cp -r "$OUT/module/." "$STAGE/opt/gothi/modules/"
chmod 755 "$STAGE/opt/gothi/modules/fmscan/fm-scan"
mkdir -p "$STAGE/usr/bin"
ln -s ../../opt/gothi/modules/fmscan/fm-scan "$STAGE/usr/bin/fm-scan"

SECTION=user/utilities
DEPENDS="gothi (>= 0.9.0), fmtx-middleware, python3.11, n900-fmrx-enabler"
DISPLAY_NAME="gothi: FM transmitter"
SHORT_DESC="Module for gothi: control the FM transmitter, find a free FM channel with the receiver"
LONG_DESC="Adds five entries to gothi (restart gothi after the installation): FM transmitter (one screen: on/off with ON AIR, the frequency with Left and Right in 100 kHz steps, the station name), FM station name and FM radio text (RDS, typed on the keyboard), FM free channel (the receiver listens on every channel and shows where nothing is heard, so the transmitter is clean there; the headset is the antenna; it never transmits; the result is saved) and FM use free channel (sets the transmitter to the next saved free channel, it stays off). The same is the command fm-scan.
Safeguards: every start asks for a confirmation, and an automatic switch-off (30 minutes, changeable) runs even when gothi is closed. It uses fmtx_client of the package fmtx-middleware and does not increase the transmitter power.
Transmit only where it is allowed: the frequency range that the phone reports is a limit of the hardware, not a permission.
Upstream: https://github.com/n900-resurrection/nokia-n900-apps"
debpack_build
