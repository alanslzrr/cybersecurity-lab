#!/bin/bash
# Runs the rules over every capture and prints "capture sid count" for each alert.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(mktemp -d)
docker run --rm --network none -v "$PWD/lab/suricata:/rules:ro" -v "$PWD/captures:/captures:ro" -v "$out:/out" \
  --entrypoint sh jasonish/suricata:7.0 -c '
  for f in /captures/*.pcap; do
    n=$(basename "$f" .pcap); mkdir -p "/out/$n"
    suricata --runmode single -r "$f" -S /rules/lab.rules -k none -l "/out/$n" --set vars.address-groups.HOME_NET="[10.20.0.0/24]" >"/out/$n/run.txt" 2>&1 || cat "/out/$n/run.txt" >&2
  done; chmod -R a+rX /out'
for d in "$out"/*/; do
  jq -r --arg n "$(basename "$d")" 'select(.event_type=="alert") | "\($n) \(.alert.signature_id) \(.alert.signature)"' "$d/eve.json" | sort | uniq -c | awk '{c=$1; $1=""; print substr($0,2) " x" c}'
done
[ -n "${KEEP:-}" ] && { rm -rf "$KEEP"; mkdir -p "$KEEP"; cp -R "$out"/. "$KEEP"/; } || true
rm -rf "$out"
