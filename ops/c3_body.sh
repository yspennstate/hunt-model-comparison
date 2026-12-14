tail -4 ~/m4t/queue/queue.log | cut -c1-170
cat ~/m4t/cx63n_canary3/STARTED ~/m4t/cx63n_canary3/DONE 2>&1 | cut -c1-80
J=$(ls -d ~/m4t/cx63n_canary3/out/*/*__* 2>/dev/null | head -1)
C=$(docker ps --format '{{.Names}}' | grep -i "$(basename "$J" | sed s/task__//)__env" | grep main | head -1)
[ -n "$C" ] && docker exec $C sh -c 'sed -n "/features/,\$p" /installed-agent/codex-home/config.toml'
for s in $(ls $J/steps 2>/dev/null); do k=$(ls $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | wc -l); sm=$(cat $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | grep -o spawn_agent | wc -l); echo "$s rollouts=$k spawn_mentions=$sm reward=$(cat $J/steps/$s/verifier/reward.json 2>/dev/null)"; done
tail -c 300 $J/steps/s0001/agent/codex.txt 2>/dev/null
ps -o pid= -p 827368 >/dev/null && echo canary2_alive || echo canary2_gone
