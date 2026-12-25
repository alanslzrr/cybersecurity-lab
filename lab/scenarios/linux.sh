#!/bin/bash
# Runs each Linux exercise in a fresh file server without network.
set -euo pipefail
cd "$(dirname "$0")/../.."
docker compose build -q linux
for s in permissions files users; do
  docker run --rm --network none --hostname files01 --add-host files01:127.0.0.1 \
    -v "$PWD/lab/scenarios:/scenarios:ro" security-lab/linux sh "/scenarios/linux-$s.sh" > "evidence/3-$s.txt" 2>&1 &
done
wait
