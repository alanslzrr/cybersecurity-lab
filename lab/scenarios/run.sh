# Recorder shared by the scenarios: prints each command, then its real output.
say() { printf '\n# %s\n' "$*"; }
run() { printf '$ %s\n' "$*"; sh -c "$*" 2>&1 || true; }
