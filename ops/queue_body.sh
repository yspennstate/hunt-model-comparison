mkdir -p ~/m4t/queue
cat > ~/m4t/queue/QUEUE <<'QEOF'
cx63n_canary3 codex gpt-6.3-astra ultra nohelp -
cx63nu codex gpt-6.3-astra ultra nohelp cx63n_canary3
cx62nu codex gpt-6.2-astra ultra nohelp cx63n_canary3
cx63nx codex gpt-6.3-astra xhigh nohelp cx63n_canary3
cx62nx codex gpt-6.2-astra xhigh nohelp cx63n_canary3
cx63nh codex gpt-6.3-astra high nohelp cx63n_canary3
cx62nh codex gpt-6.2-astra high nohelp cx63n_canary3
QEOF
echo 29 > ~/m4t/queue/NETMAX; echo 52 > ~/m4t/queue/LOADMAX; echo 85 > ~/m4t/queue/METERMAX
cat > ~/m4t/queue/check_nohelp.sh <<'CEOF'
#!/bin/bash
# PASS when every graded step is 1.0, each step has exactly one rollout, and no SubAgentActivity appears.
D=~/m4t/$1; J=$(ls -d $D/out/*/*__* 2>/dev/null | head -1); [ -z "$J" ] && { echo "NOJOB"; exit 1; }
bad=0; n=0
for s in $(ls $J/steps); do
  n=$((n+1)); r=$(cat $J/steps/$s/verifier/reward.json 2>/dev/null | grep -o '[0-9.]*' | head -1)
  k=$(ls $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | wc -l)
  sa=$(cat $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | grep -c SubAgentActivity)
  sp=$(cat $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | grep -c '"type":"function_call","name":"spawn_agent"')
  echo "$s reward=$r rollouts=$k subagent=$sa spawn_calls=$sp"
  [ "$r" != "1.0" ] && [ "$r" != "1" ] && bad=1; [ "$k" != 1 ] && bad=1; [ "$sa" != 0 ] && bad=1; [ "$sp" != 0 ] && bad=1
done
[ $n -ge 2 ] && [ $bad = 0 ] && echo PASS || echo FAIL
CEOF
chmod +x ~/m4t/queue/check_nohelp.sh
cat > ~/m4t/queue/run_queue.sh <<'REOF'
#!/bin/bash
Q=~/m4t/queue; log() { echo "$(date -u +%FT%TZ) $*" >> $Q/queue.log; }
echo $$ > $Q/PID; log "queue start pid $$"
meter() { ls -t ~/m4t/*/out/*/*__*/steps/*/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | head -3 | xargs -r grep -ho '"used_percent":[0-9.]*' | tail -1 | cut -d: -f2 | cut -d. -f1; }
while [ ! -f $Q/STOP ]; do
  line=""
  while read a ag m e nh dep; do
    [ -z "$a" ] && continue; [ -f ~/m4t/$a/STARTED ] && continue; [ -f ~/m4t/$a/SKIPPED ] && continue
    if [ "$dep" != "-" ]; then
      [ -f ~/m4t/$dep/DONE ] || continue
      [ -f $Q/CHECK_$dep ] || { $Q/check_nohelp.sh $dep > $Q/CHECK_$dep 2>&1; log "check $dep: $(tail -1 $Q/CHECK_$dep)"; }
      [ "$(tail -1 $Q/CHECK_$dep)" = PASS ] || continue
    fi
    line="$a $ag $m $e $nh"; break
  done < $Q/QUEUE
  [ -z "$line" ] && { sleep 60; continue; }
  if [ -n "$line" ]; then
    set -- $line; a=$1
    N=$(docker network ls -q | wc -l); F=$(df -BG --output=avail / | tail -1 | tr -dc 0-9)
    L=$(cut -d' ' -f2 /proc/loadavg | cut -d. -f1); MT=$(meter); MT=${MT:-0}
    if [ $N -lt $(cat $Q/NETMAX) ] && [ $F -ge 9 ] && [ $L -lt $(cat $Q/LOADMAX) ] && [ $MT -lt $(cat $Q/METERMAX) ]; then
      if [ ! -d ~/m4t/$a/task ]; then mkdir -p ~/m4t/$a; cp -rL ~/m4t/cx63u/task ~/m4t/$a/task; fi
      CS=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard/steps; ok=1
      for st in $(ls ~/m4t/$a/task/steps); do diff -rq ~/m4t/$a/task/steps/$st $CS/$st >/dev/null || ok=0; done
      if [ $ok = 0 ]; then log "SKIP $a steps differ from certified"; touch ~/m4t/$a/SKIPPED; continue; fi
      python3 ~/.local/share/nonet/nonet_check.py ~/m4t/$a/task >/dev/null 2>&1 || { log "SKIP $a nonet_check failed"; touch ~/m4t/$a/SKIPPED; continue; }
      log "launch $line nets=$N disk=${F}G load=$L meter=$MT"
      bash ~/m4t_launch.sh $line >> $Q/queue.log 2>&1
      sleep 120
    else
      [ $((RANDOM % 10)) = 0 ] && log "hold $a nets=$N disk=${F}G load=$L meter=$MT"
      sleep 30
    fi
  fi
done
log "queue stop"
REOF
chmod +x ~/m4t/queue/run_queue.sh
sleep 25
[ -f ~/m4t/queue/PID ] && kill $(cat ~/m4t/queue/PID) 2>/dev/null; sleep 2; false && kill -0 $(cat ~/m4t/queue/PID) 2>/dev/null && echo "queue already running" || { setsid nohup ~/m4t/queue/run_queue.sh >/dev/null 2>&1 < /dev/null & sleep 3; }
cat ~/m4t/queue/queue.log | tail -5
ls ~/m4t/cx63n_canary3/STARTED 2>/dev/null && echo canary_started
