#!/usr/bin/env bash
set -euo pipefail
if command -v termux-battery-status >/dev/null 2>&1; then
  BATT=$(termux-battery-status 2>/dev/null | tr -d '\n' || echo '{"status":"unavailable"}')
else
  BATT='{"status":"termux-api-not-installed"}'
fi
if command -v termux-wifi-connectioninfo >/dev/null 2>&1; then
  WIFI=$(termux-wifi-connectioninfo 2>/dev/null | tr -d '\n' || echo '{"supplicant_state":"unavailable"}')
else
  WIFI='{"supplicant_state":"termux-api-not-installed"}'
fi
printf '{"spark":"spark_termux_edge","battery":%s,"wifi":%s}\n' "$BATT" "$WIFI"
