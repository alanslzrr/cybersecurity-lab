#!/bin/sh
set -eu
groupadd catalogue; groupadd finance; groupadd operations
useradd -m -s /bin/bash -g catalogue -c "Nerea Vidal" nvidal
useradd -m -s /bin/bash -g catalogue -c "Marco Leal" mleal
useradd -m -s /bin/bash -g finance   -c "Ines Prado" iprado
useradd -m -s /bin/bash -g operations -c "Teo Rivas" trivas

d=/srv/catalogue
mkdir -p $d/drafts $d/exports
printf 'sku,price\nBR-1001,129.00\nBR-1002,89.50\n' > $d/prices.csv
printf 'supplier,discount\nAlto,18\n' > $d/supplier_terms.csv
printf 'Spring campaign, first version\n' > $d/drafts/spring.md
printf 'db_user=catalogue\ndb_password=example-only\n' > $d/.sync.conf
printf '#!/bin/sh\necho "catalogue exported"\n' > $d/exports/export.sh
chown -R nvidal:catalogue $d
chmod 777 $d
chmod 666 $d/prices.csv
chmod 664 $d/supplier_terms.csv
chmod 644 $d/.sync.conf
chmod 775 $d/drafts
chmod 755 $d/exports
chmod 777 $d/exports/export.sh

l=/srv/logs
mkdir -p $l/2024 /srv/incoming
i=0
while [ $i -lt 240 ]; do
  h=$(printf '%02d' $((i / 10))); m=$(printf '%02d' $((i % 10 * 6)))
  case $((i % 24)) in
    5)  echo "2024-05-14T$h:$m:00 vpn01 LOGIN_FAILED user=trivas src=198.51.100.23" ;;
    11) echo "2024-05-14T$h:$m:00 vpn01 LOGIN_FAILED user=root src=203.0.113.45" ;;
    17) echo "2024-05-14T$h:$m:00 vpn01 LOGIN_FAILED user=admin src=203.0.113.45" ;;
    *)  echo "2024-05-14T$h:$m:00 vpn01 LOGIN_OK user=nvidal src=10.20.0.10" ;;
  esac
  i=$((i + 1))
done > $l/2024/vpn.log
echo "2024-05-14 backup finished without errors" > $l/2024/backup.log
echo "2023-11-02 backup finished without errors" > $l/backup-old.log
touch -d '2023-11-02' $l/backup-old.log
printf 'invoice 1\n' > /srv/incoming/invoice-0412.pdf
printf 'invoice 2\n' > /srv/incoming/invoice-0413.pdf
printf 'temporary\n' > /srv/incoming/~lock.tmp
chown -R root:operations $l /srv/incoming
chmod -R g+rwX $l /srv/incoming
