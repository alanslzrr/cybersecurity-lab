# Workstation, probe and capture container used by every network scenario.
FROM debian:12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      acl apache2-utils ca-certificates curl dnsmasq dnsutils hping3 iproute2 \
      iputils-ping jq nmap openssl procps sudo tcpdump tshark \
 && rm -rf /var/lib/apt/lists/*
CMD ["sleep", "infinity"]
