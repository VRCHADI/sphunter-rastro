#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
umask 077

source /etc/os-release
memoria=$(awk '
  /^MemTotal:/ {total=$2}
  /^MemAvailable:/ {disponivel=$2; ok=1}
  END {
    if (!ok || total<=0) exit 1
    printf "%.0f MiB em uso de %.0f MiB", (total-disponivel)/1024, total/1024
  }' /proc/meminfo)
disco=$(df -BM --output=used,size,pcent / | awk '
  NR==2 {printf "%d MiB em uso de %d MiB (%s)", $1, $2, $3}
  END {if (NR!=2) exit 1}')

tmp=$(mktemp ./relatorio.XXXXXXXX)
trap 'rm -f -- "$tmp"' EXIT
printf 'Sistema: %s\nMemória: %s\nDisco (/): %s\n' "$PRETTY_NAME" "$memoria" "$disco" > "$tmp"
mv -fT -- "$tmp" relatorio.txt
