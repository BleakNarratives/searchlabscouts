#!/usr/bin/env bash
set -euo pipefail
ARCH=$(uname -m)
UPTIME_SEC=$(awk '{print int($1)}' /proc/uptime 2>/dev/null || echo 0)
LOAD_1M=$(awk '{print $1}' /proc/loadavg 2>/dev/null || echo "0.00")
MEM_TOTAL_KB=$(awk '/^MemTotal:/ {print $2}' /proc/meminfo 2>/dev/null || echo 0)
MEM_AVAIL_KB=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo 2>/dev/null || awk '/^MemFree:/ {print $2}' /proc/meminfo 2>/dev/null || echo 0)
DISK_FREE_KB=$(df -k "$HOME" 2>/dev/null | awk 'NR==2 {print $4}' || echo 0)
printf '{"spark":"spark_sys_bash","arch":"%s","uptime_sec":%s,"load_1m":%s,"mem_total_mb":%s,"mem_avail_mb":%s,"disk_free_mb":%s}\n' \
  "$ARCH" "$UPTIME_SEC" "$LOAD_1M" "$((MEM_TOTAL_KB/1024))" "$((MEM_AVAIL_KB/1024))" "$((DISK_FREE_KB/1024))"
