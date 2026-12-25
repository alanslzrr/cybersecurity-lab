#!/bin/sh
# sql.sh <file.sql>: prints every statement and the table returned by MariaDB.
while IFS= read -r line; do
  case $line in
    --*) printf '\n%s\n' "$line" ;;
    ?*)  printf 'MariaDB [brisa]> %s\n' "$line" | fold -s -w 118
         echo "$line" | mariadb -uroot -plab-root --table brisa ;;
  esac
done < "$1"
