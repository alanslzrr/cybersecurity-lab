# Wireshark on a virtual display, so that screenshots can be taken from a script.
FROM debian:12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      dbus-x11 fonts-dejavu imagemagick openbox wireshark xdotool xvfb adwaita-icon-theme \
 && rm -rf /var/lib/apt/lists/*
COPY shot.sh /usr/local/bin/shot
RUN chmod +x /usr/local/bin/shot
ENTRYPOINT ["shot"]
