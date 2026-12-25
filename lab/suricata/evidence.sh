#!/bin/bash
# Writes the transcript used by document 7.1.
set -euo pipefail
cd "$(dirname "$0")/../.."
KEEP=build/suricata lab/suricata/analyse.sh > build/alerts.txt
o=build/suricata/05-suspicious
{ printf '\n# Alerts by capture: capture, rule, message, number of alerts\n$ lab/suricata/analyse.sh\n'; cat build/alerts.txt
  printf '\n# fast.log of the capture with suspicious activity\n$ cut -c1-170 fast.log\n'; cut -c1-170 "$o/fast.log"
  printf '\n# One alert in eve.json\n$ jq '\''select(.alert.signature_id==1000003) | {timestamp,src_ip,dest_ip,alert,http}'\'' eve.json\n'
  jq 'select(.event_type=="alert" and .alert.signature_id==1000003) | {timestamp,src_ip,dest_ip,alert:(.alert|{signature_id,signature,category,severity}),http:(.http|{hostname,url,http_method,status})}' "$o/eve.json"
  printf '\n# Event types recorded besides the alerts\n$ jq -r .event_type eve.json | sort | uniq -c\n'; jq -r .event_type "$o/eve.json" | sort | uniq -c
} > evidence/7.1-suricata.txt
