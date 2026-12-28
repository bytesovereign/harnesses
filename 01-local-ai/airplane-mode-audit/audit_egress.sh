#!/bin/sh
# Sample sockets owned by a single local process. No packet contents are read.
set -eu
pid=${1:-}
count=${2:-10}
for n in "$pid" "$count"; do
    case $n in ''|0*|*[!0-9]*) echo "usage: $0 PID [SAMPLES]" >&2; exit 2 ;; esac
done
backend=${BACKEND:-ss}
if [ -z "${BACKEND:-}" ] && ! command -v ss >/dev/null; then backend=lsof; fi
case $backend in ss|lsof) ;; *) echo "BACKEND must be ss or lsof" >&2; exit 2 ;; esac
command -v "$backend" >/dev/null || { echo "Install ss or lsof" >&2; exit 2; }

printf 'UTC PID TYPE LOCAL PEER\n'
while [ "$count" -gt 0 ]; do
    kill -0 "$pid" 2>/dev/null || { echo "PID $pid exited or inaccessible" >&2; exit 1; }
    if [ "$backend" = ss ]; then
        rows=$(ss -H -n -a -t -u -p)
    else
        # lsof exits 1 with no matching sockets. Keep diagnostic errors visible.
        rows=$(lsof -nP -a -p "$pid" -iTCP -iUDP || [ "$?" = 1 ])
    fi
    printf '%s\n' "$rows" | awk -v pid="$pid" -v backend="$backend" -v now="$(date -u +%FT%TZ)" '
        function record(proto, src, dst, listen,    port) {
            port = src
            sub(/^.*:/, "", port)
            if (listen) { server[port] = 1; return }
            if (dst !~ /:[0-9]+$/) return
            if (proto == "udp" && dst !~ /:53$/) return
            label = dst ~ /:53$/ ? "DNS/" toupper(proto) : "TCP"
            line[++n] = now " " pid " " label " " src " " dst
            if (proto == "tcp") localport[n] = port
        }
        backend == "ss" && index($0, "pid=" pid ",") {
            record($1, $5, $6, $2 == "LISTEN")
        }
        backend == "lsof" && $2 == pid {
            for (i=3; i<NF; i++) if ($i == "TCP" || $i == "UDP") {
                split($(i+1), endpoints, "->")
                record(tolower($i), endpoints[1], endpoints[2], $NF == "(LISTEN)")
                break
            }
        }
        END {
            for (i=1; i<=n; i++) if (!(localport[i] in server)) print line[i]
        }'
    count=$((count - 1))
    if [ "$count" -gt 0 ]; then sleep 1; fi
done
