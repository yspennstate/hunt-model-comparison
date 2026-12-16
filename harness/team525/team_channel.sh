#!/bin/sh
# Local team channel: an append-only log under /team. No network. Source this file in each agent's shell.
# team_say "msg"  -> appends "<UTC time> <AGENT_ID>: msg" atomically (flock when available)
# team_read       -> prints lines added since this agent's last read
TEAM_DIR="${TEAM_DIR:-/team}"
mkdir -p "$TEAM_DIR/work" "$TEAM_DIR/.seen"
touch "$TEAM_DIR/channel.log"
team_say() {
  line="$(date -u +%Y-%m-%dT%H:%M:%SZ) ${AGENT_ID:-unknown}: $*"
  if command -v flock >/dev/null 2>&1; then
    ( flock 9; printf '%s\n' "$line" >> "$TEAM_DIR/channel.log" ) 9>"$TEAM_DIR/.lock"
  else
    printf '%s\n' "$line" >> "$TEAM_DIR/channel.log"
  fi
}
team_read() {
  seen="$TEAM_DIR/.seen/${AGENT_ID:-unknown}"
  n=$(cat "$seen" 2>/dev/null || echo 0)
  total=$(wc -l < "$TEAM_DIR/channel.log")
  tail -n +"$((n + 1))" "$TEAM_DIR/channel.log"
  echo "$total" > "$seen"
}
