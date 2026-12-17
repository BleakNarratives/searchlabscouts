
if [ "${SEARCHLABSCOUTS_ENABLE_SESSION_CAPTURE:-0}" = "1" ]; then
  if ! pgrep -f "dissonance_daemon.py" >/dev/null 2>&1; then
    SEARCHLABSCOUTS_ENABLE_SESSION_CAPTURE=1 nohup python3 "$HOME/searchlabscouts/dissonance_daemon.py" >/dev/null 2>&1 &
  fi

  tui_watch() {
    local bin="$1"; shift
    local command_string
    printf -v command_string '%q ' "$bin" "$@"
    script -q -f -c "$command_string" |
      python3 "$HOME/searchlabscouts/redact_stream.py" "$HOME/searchlabscouts/ledger/tui_stream.log"
    local -a pipeline_status=("${PIPESTATUS[@]}")
    return "${pipeline_status[0]}"
  }
  command -v gemini >/dev/null 2>&1 && alias gemini='tui_watch gemini'
  command -v codex >/dev/null 2>&1 && alias codex='tui_watch codex'
fi
