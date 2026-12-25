#!/bin/bash
# SQL exercises and vulnerability assessment of the database server.
set -euo pipefail
cd "$(dirname "$0")/../.."
docker compose rm -sfv db >/dev/null 2>&1
docker compose up -d --wait db workstation >/dev/null 2>&1
for q in filters joins; do
  docker compose exec -T db sh /lab/scenarios/sql.sh "/lab/sql/$q.sql" > "evidence/3-sql-$q.txt" 2>&1
done
say() { printf '\n# %s\n' "$*"; }
db() { printf 'db$ %s\n' "$1"; docker compose exec -T db sh -c "$1" 2>&1 || true; }
ws() { printf 'ws-010$ %s\n' "$1"; docker compose exec -T workstation sh -c "$1" 2>&1 || true; }
root() { printf 'MariaDB> %s\n' "$1" | fold -s -w 118; docker compose exec -T db mariadb -uroot -plab-root --table -e "$1" 2>&1 || true; }
checks() {
  ws "nmap -Pn -n -p 3306 10.20.0.30 | grep 3306/"
  root "SELECT User, Host, JSON_VALUE(Priv, '\$.access') + 0 > 0 AS global_rights, JSON_VALUE(Priv, '\$.authentication_string') = '' AS empty_password FROM mysql.global_priv WHERE User NOT IN ('mariadb.sys', 'healthcheck') ORDER BY User, Host;"
  root "SELECT @@require_secure_transport AS tls_required, @@local_infile AS local_infile;"
  db "mariadb -h 10.20.0.30 -u report --skip-password --skip-ssl-verify-server-cert -e 'SELECT COUNT(*) AS readable_employees FROM brisa.employees'"
  db "mariadb -h 10.20.0.30 -u shop -pshop -e 'SELECT COUNT(*) AS password_hashes FROM mysql.global_priv'"
  db "mariadb -h 10.20.0.30 -u root -plab-root -e 'SELECT CURRENT_USER() AS remote_administrator'"
}
{ say "Findings"; checks
  db "mariadb -h 10.20.0.30 -u shop -pshop --skip-ssl -e 'SELECT 1 AS unencrypted_session'"
  say "Remediation (lab/sql/remediation.sql)"
  docker compose exec -T db sh -c 'mariadb -uroot -plab-root < /lab/sql/remediation.sql' && echo "applied without errors"
  say "Same checks after the remediation"; checks
  db "mariadb -h 10.20.0.30 -u shop -pLab-shop-7Qv2xT9m -e 'SELECT COUNT(*) AS readable_devices FROM brisa.devices'"
  db "mariadb -h 10.20.0.30 -u shop -pLab-shop-7Qv2xT9m -e 'SELECT COUNT(*) FROM brisa.login_events'"
  db "mariadb -h 10.20.0.30 -u shop -pLab-shop-7Qv2xT9m --skip-ssl -e 'SELECT 1'"
} > evidence/4.7-database.txt
