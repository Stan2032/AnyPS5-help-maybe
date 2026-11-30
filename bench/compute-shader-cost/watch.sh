#!/bin/bash
# watch.sh LIMIT_SECONDS LOG CMD...
# Runs CMD with its output in LOG, polls its RSS, kills it above $RSS_LIMIT_KIB (default 12 GiB) or after the time limit.
limit="$1"; log="$2"; shift 2
"$@" > "$log" 2>&1 &
pid=$!
peak=0; start=$SECONDS
while kill -0 "$pid" 2>/dev/null; do
    rss=$(awk '/VmRSS/{print $2}' "/proc/$pid/status" 2>/dev/null)
    [ -n "$rss" ] && [ "$rss" -gt "$peak" ] && peak=$rss
    if [ -n "$rss" ] && [ "$rss" -gt "${RSS_LIMIT_KIB:-12000000}" ]; then kill -9 "$pid"; echo "KILLED_OVER_RSS_LIMIT"; fi
    if [ $((SECONDS - start)) -gt "$limit" ]; then kill -9 "$pid"; echo "KILLED_AFTER_${limit}s"; fi
    sleep 0.25
done
wait "$pid" 2>/dev/null
echo "watch_peak_mib=$((peak / 1024))"
