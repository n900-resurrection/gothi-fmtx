#!/bin/bash
# Package gothi-fmtx: make -C apps/gothi-fmtx deb
# Output: /project/build/deb/gothi-fmtx_<VERSION>-<REV>_armel.deb
set -euo pipefail
PROJ=/project
. "$PROJ/scripts/debpack.sh"

PKG=gothi-fmtx
VERSION="${VERSION:-0.2.0}"
OUT="$PROJ/build/out/gothi-fmtx-$VERSION"
STAGE="$PROJ/build/deb/stage-$PKG"
[ -f "$OUT/module/fmtx/module.json" ] || { echo "Missing build output in $OUT, run build.sh first (make build)"; exit 1; }

rm -rf "$STAGE"
mkdir -p "$STAGE/opt/gothi/modules"
cp -r "$OUT/module/." "$STAGE/opt/gothi/modules/"

SECTION=user/utilities
DEPENDS="gothi (>= 0.9.0), fmtx-middleware"
DISPLAY_NAME="gothi: FM transmitter"
SHORT_DESC="Module for gothi: control the FM transmitter"
LONG_DESC="Adds three entries to gothi (restart gothi after the installation): FM transmitter (one screen: on/off with ON AIR, the frequency with Left and Right in 100 kHz steps, the station name), FM station name and FM radio text (RDS, typed on the keyboard).
Safeguards: every start asks for a confirmation, and an automatic switch-off (30 minutes, changeable) runs even when gothi is closed. It uses fmtx_client of the package fmtx-middleware and does not increase the transmitter power.
Transmit only where it is allowed: the frequency range that the phone reports is a limit of the hardware, not a permission.
Upstream: https://github.com/n900-resurrection/nokia-n900-apps"
debpack_build
