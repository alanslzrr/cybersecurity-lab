#!/bin/sh
# shot <capture> <display filter> <packet number> <output.png>
set -eu
export DISPLAY=:9 HOME=/tmp/home XDG_RUNTIME_DIR=/tmp/run QT_SCALE_FACTOR=1.5
mkdir -p "$HOME/.config/wireshark" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
cat > "$HOME/.config/wireshark/preferences" <<'P'
gui.ask_unsaved: FALSE
gui.update.enabled: FALSE
nameres.network_name: FALSE
gui.toolbar_main_style: 0
P
cat > "$HOME/.config/wireshark/recent" <<'P'
gui.toolbar_main_show: FALSE
gui.geometry_main_maximized: TRUE
gui.packet_bytes_show: TRUE
P
Xvfb :9 -screen 0 2000x1240x24 >/dev/null 2>&1 &
sleep 1
openbox >/dev/null 2>&1 &
wireshark -r "$1" -Y "$2" -g "$3" >/dev/null 2>&1 &
window=""
for _ in $(seq 1 40); do
  window=$(xdotool search --onlyvisible --name "$(basename "$1")" 2>/dev/null | head -1 || true)
  [ -n "$window" ] && break
  sleep 0.5
done
[ -n "$window" ] || { echo "Wireshark window not found" >&2; exit 1; }
xdotool windowsize "$window" 100% 100%
sleep 3
import -window "$window" "$4"
