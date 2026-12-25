# File server of the lab company, with the permission and account problems to be fixed.
FROM debian:12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends acl sudo \
 && rm -rf /var/lib/apt/lists/*
COPY seed.sh /tmp/seed.sh
RUN sh /tmp/seed.sh && rm /tmp/seed.sh
CMD ["sleep", "infinity"]
