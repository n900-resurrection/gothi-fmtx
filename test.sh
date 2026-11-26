TEST_NAME=gothi-fmtx
need_pkg gothi-fmtx
tmpdir
ok transmitter-manifest test -f /opt/gothi/modules/fmtx/module.json
contains module-switch "FM transmitter (switch)" sh -c 'PYTHONPATH=/opt/gothi/lib python3 -W ignore -m gothi --modules'
contains module-rds-name "FM station name (ask)" sh -c 'PYTHONPATH=/opt/gothi/lib python3 -W ignore -m gothi --modules'
contains module-rds-text "FM radio text (ask)" sh -c 'PYTHONPATH=/opt/gothi/lib python3 -W ignore -m gothi --modules'
contains no-module-errors "0 failed" sh -c 'PYTHONPATH=/opt/gothi/lib python3 -W ignore -m gothi --modules'

# a value of a manifest: M <module> <key> [<key inside the level>]
M() {
    PYTHONPATH=/opt/gothi/lib python3 -W ignore -c '
import json, sys
d = json.load(open("/opt/gothi/modules/%s/module.json" % sys.argv[1]))
for k in sys.argv[2:]:
    d = d[k]
print(d)' "$@"
}

# the safeguards of the transmitter are in the manifest: a confirmation before every start and an automatic switch-off
safeguards() {
    [ -n "$(M fmtx confirm)" ] && [ "$(M fmtx auto_off)" -gt 0 ] && echo safeguards-present
}
contains safeguards "safeguards-present" safeguards

state_matches_manifest() {
    state=$(su user -c "fmtx_client 2>&1 | sed -n 's/^state=//p'") || return
    case "$state" in enabled|disabled) ;; *) return 1 ;; esac
    cmd=$(M fmtx status) || return
    if su user -c "$cmd" >/dev/null 2>&1; then result=enabled; else result=disabled; fi
    [ "$state" = "$result" ]
}
ok status-matches-manifest state_matches_manifest

frequency_matches_manifest() {
    expected=$(su user -c "fmtx_client 2>&1 | sed -n 's/^frequency=//p'") || return
    cmd=$(M fmtx level get) || return
    actual=$(su user -c "$cmd") || return
    case "$actual" in ''|*[!0-9]*) return 1 ;; esac
    [ "$actual" = "$expected" ]
}
ok frequency-get-matches-manifest frequency_matches_manifest

# the RDS name through the manifest of the module, with the value that it has now (nothing changes) and while the transmitter is off;
# afterwards the exact old value is put back (the middleware pads the name to 8 characters)
rds_name_roundtrip() {
    [ "$(su user -c "fmtx_client 2>&1 | sed -n 's/^state=//p'")" = disabled ] || { echo "transmitter is on: skipped"; return; }
    orig=$(su user -c "fmtx_client 2>&1 | sed -n 's/^rds_ps=//p'")
    M fmtx-rds-name run > "$TESTDIR/run.sh"; chmod 644 "$TESTDIR/run.sh"; chmod 755 "$TESTDIR"
    out=$(su user -c "GOTHI_INPUT='$orig' sh $TESTDIR/run.sh")
    su user -c "fmtx_client -s \"$orig\"" >/dev/null 2>&1
    case "$out" in "Station name set:"*) echo "rds-name-ok" ;; *) echo "got: $out" ;; esac
}
contains rds-name-roundtrip "rds-name-ok" rds_name_roundtrip
contains transmitter-still-off "state=disabled" sh -c 'su user -c "fmtx_client 2>&1" | grep "^state="'
summary
