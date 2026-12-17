
# Auto-start Cognitive Dissonance Daemon if not already running
if ! pgrep -f "dissonance_daemon.py" >/dev/null 2>&1; then
  nohup python3 "$HOME/searchlabscouts/dissonance_daemon.py" >/dev/null 2>&1 &
fi

# Zero-lag PTY stream wrapper for interactive TUI AI CLIs
tui_watch() {
  local bin="$1"; shift
  script -q -f -a "$HOME/searchlabscouts/ledger/tui_stream.log" -c "$bin $*"
}
command -v gemini >/dev/null 2>&1 && alias gemini='tui_watch gemini'
command -v codex >/dev/null 2>&1 && alias codex='tui_watch codex'
