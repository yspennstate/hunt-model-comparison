D=~/m4t/cx63n_canary2
touch ~/m4t/queue/STOP; sleep 1
P=$(pgrep -f "harbor run -p $D/task" | head -1); echo "harbor_pid=$P"; [ -n "$P" ] && kill -INT $P
J=$(ls -d $D/out/*/*__* | head -1)
for f in $J/steps/s0001/agent/sessions/*/*/*/rollout-*.jsonl; do echo "== $(basename $f)"; grep -n spawn_agent $f | cut -c1-60 | head -3; grep -o '"type":"function_call","name":"[a-z_]*"' $f | sort | uniq -c; grep -o '"type":"[a-z_]*_call[a-z_]*"' $f | sort | uniq -c | head; done
f=$(ls $J/steps/s0001/agent/sessions/*/*/*/rollout-*.jsonl | head -1)
grep -o '.\{200\}SubAgentActivity.\{300\}' $f | head -2
sleep 40; pgrep -f "harbor run -p $D/task" >/dev/null && echo still_running || echo stopped; docker ps --format '{{.Names}}' | grep -ic "$(basename $J | sed s/task__//)"
