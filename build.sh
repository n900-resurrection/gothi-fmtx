#!/bin/bash
# Nothing to compile: check the manifests and copy them to build/out.   make -C apps/gothi-fmtx build
# Output: /project/build/out/gothi-fmtx-$VERSION/module/
set -euo pipefail
VERSION="${VERSION:-0.2.0}"
PROJ=/project
HERE="$PROJ/apps/gothi-fmtx"
OUT="$PROJ/build/out/gothi-fmtx-$VERSION"
python3 -I - "$HERE/module" <<'PY'
import json, os, sys
base = sys.argv[1]
want = {"fmtx": "switch", "fmtx-rds-name": "ask", "fmtx-rds-text": "ask"}
for name, kind in want.items():
    d = json.load(open(os.path.join(base, name, "module.json")))
    assert d["type"] == kind, name
    assert d.get("requires") == ["/usr/bin/fmtx_client"], name
    print("manifest ok:", d["title"])
d = json.load(open(os.path.join(base, "fmtx", "module.json")))
assert d.get("confirm") and d.get("auto_off", 0) > 0 and d.get("level"), "the transmitter keeps its safeguards"
PY
rm -rf "$OUT"; mkdir -p "$OUT"
cp -r "$HERE/module" "$OUT/module"
