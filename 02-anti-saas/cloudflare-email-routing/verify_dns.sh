#!/bin/sh
set -eu
domain=${1-}
if [ "$#" -ne 1 ] || [ "${#domain}" -gt 253 ] ||
   ! printf '%s\n' "$domain" | LC_ALL=C awk -F. '
      NF < 2 {exit 1}
      {for(i=1;i<=NF;i++) if(length($i)>63 || $i !~ /^[a-zA-Z0-9-]+$/ || $i ~ /^-|-$/) exit 1}
      END {if(NR != 1) exit 1}'; then
    echo "Usage: $0 example.com" >&2
    exit 2
fi
command -v dig >/dev/null || { echo "Install dig (bind-tools or dnsutils)" >&2; exit 2; }
lookup() {
    dig +time=4 +tries=2 +short -q "$domain." -t "$1"
}
printf '\nMX  /  %s\n\n' "$domain"
mx=$(lookup MX)
mx=$(printf '%s\n' "$mx" | LC_ALL=C sort -n)
printf '%s\n' "$mx"
printf '\nTXT  /  SPF\n\n'
txt=$(lookup TXT)
spf=$(printf '%s\n' "$txt" | awk 'tolower($0) ~ /^"v=spf1[ "]/ {print}')
printf '%s\n' "$spf"
if ! printf '%s\n' "$mx" | grep -Eq '^[0-9]+[[:space:]]+[^. ]' ||
   [ "$(printf '%s\n' "$spf" | grep -c '^"')" -ne 1 ]; then
    echo "Expected mail exchanger(s) and one SPF record" >&2
    exit 1
fi
