#!/bin/bash
# team_step.sh - one hunt step for a team of $TEAM_N agents in this container (run by team_agent.py).
# Exits 1 unless all $TEAM_N agents started and at least one finished a try cleanly; each agent's status is logged.
set -u
INSTR=$(cat /team/step_${STEP_NO}_instruction.md)  # uploaded by team_agent as a file (no size limit, not argv)
echo "[$(date -u +%FT%TZ)] step $STEP_NO starts" >> /team/channel.log
PROMPT="$(cat /kit/TEAM_BRIEF.md)

You are agent \$ME of a team of $TEAM_N working the same step at the same time. Post with: . /kit/team_channel.sh; team_say \"message\" (read new lines with team_read). Read /team/channel.log and /team/DECISIONS.md often. You work in /app.
Current step ($STEP_NO), its full instruction:
$INSTR"
pids=()
for i in $(seq 1 "$TEAM_N"); do
  ME="${TEAM}${i}"; H=/agents/$ME; mkdir -p $H
  (
    export HOME=$H AGENT_ID=$ME TEAM_DIR=/team
    if [ "$TEAM" = codex ]; then
      # one shared CODEX_HOME per team: four copies of one sign-in would rotate each other's refresh token
      export CODEX_HOME=/agents/codex_home
    fi
    [ "$TEAM" = claude ] && export CLAUDE_CODE_OAUTH_TOKEN="$(cat /agents/.cred)"
    P="${PROMPT//\$ME/$ME}"
    printf "%s" "$P" > $H/prompt_$STEP_NO.md
    echo "$(date -u +%s)" > $H/start_$STEP_NO
    t=0; ok=0; waits=0
    until [ $t -ge "$MAX_TRIES" ]; do
      t=$((t+1))
      if $AGENT_CMD $STDIN_ARG < $H/prompt_$STEP_NO.md > $H/step_${STEP_NO}_try$t.log 2>&1; then
        # a CLI can print its limit and still exit 0: read the log tail before calling the try clean
        if tail -n 8 $H/step_${STEP_NO}_try$t.log | grep -qiE "hit your usage limit|usage limit reached|limit reached\b.*(reset|try again)|you.ve hit your limit|5-hour limit|weekly limit" && [ $waits -lt 1200 ]; then
          waits=$((waits+1)); t=$((t-1)); echo "[$(date -u +%FT%TZ)] $ME waiting on a usage limit, exit 0 ($waits)" >> /team/channel.log; sleep 600; continue
        fi
        # a limit at the wait cap is exhausted, never clean
        if tail -n 8 $H/step_${STEP_NO}_try$t.log | grep -qiE "hit your usage limit|usage limit reached|you.ve hit your limit|5-hour limit|weekly limit"; then
          echo "[$(date -u +%FT%TZ)] $ME limit wait cap reached, exhausted" >> /team/channel.log; break
        fi
        ok=1; break
      fi
      # a usage limit is a wait, not a failed try (cap 1200 waits of 10 min = 8.3 days, past a weekly reset)
      if tail -n 8 $H/step_${STEP_NO}_try$t.log | grep -qiE "hit your usage limit|usage limit reached|limit reached\b.*(reset|try again)|you.ve hit your limit|5-hour limit|weekly limit|rate limit|try again (at|in)" && [ $waits -lt 1200 ]; then
        waits=$((waits+1)); t=$((t-1)); echo "[$(date -u +%FT%TZ)] $ME waiting on a usage limit ($waits)" >> /team/channel.log; sleep 600; continue
      fi
      echo "[$(date -u +%FT%TZ)] $ME try $t failed" >> /team/channel.log
      sleep 20
    done
    if [ $ok = 1 ]; then st=ok; else st=FAILED; fi
    echo "[$(date -u +%FT%TZ)] $ME $st step $STEP_NO after $t tries" >> /team/channel.log
    echo "$t $(date -u +%s) waits=$waits" > $H/end_$STEP_NO
    [ $ok = 1 ]
  ) &
  pids+=($!)
done
good=0; i=0
for p in "${pids[@]}"; do
  i=$((i+1)); wait $p; rc=$?; [ $rc -eq 0 ] && good=$((good+1))
  M=${TEAM}$i; echo "MEMBER step=$STEP_NO me=$M rc=$rc start=$(cat /agents/$M/start_$STEP_NO 2>/dev/null) tries_end=$(cat /agents/$M/end_$STEP_NO 2>/dev/null)"
done
echo "[$(date -u +%FT%TZ)] step $STEP_NO ends: $good of $TEAM_N agents finished a try cleanly" >> /team/channel.log
echo "step=$STEP_NO started=${#pids[@]} of=$TEAM_N clean=$good" >> /team/step_status.log
echo "SUMMARY step=$STEP_NO started=${#pids[@]} of=$TEAM_N clean=$good"
echo "=====FENCE $FENCE====="
tail -20 /team/channel.log; echo "--- DECISIONS.md tail"; tail -30 /team/DECISIONS.md
[ "${#pids[@]}" -eq "$TEAM_N" ] && [ "$good" -ge 1 ] || exit 1
