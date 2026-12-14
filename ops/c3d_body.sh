D=~/m4t/cx63n_canary3; cat $D/DONE 2>/dev/null; J=$(ls -d $D/out/*/*__* 2>/dev/null | head -1); echo "job=$J"
T=$(basename "$J" | sed 's/task__//'); C=""; [ -n "$T" ] && C=$(docker ps --format '{{.Names}}' | grep -i "task__${T}__env" | grep main | head -1)
[ -n "$C" ] && docker exec $C sh -c 'sed -n "/features/,\$p" /installed-agent/codex-home/config.toml'
for s in $(ls $J/steps 2>/dev/null); do k=$(ls $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | wc -l); sm=$(cat $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | grep -o spawn_agent | wc -l); sa=$(cat $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | grep -c SubAgentActivity); echo "$s rollouts=$k subagent=$sa spawn_mentions=$sm reward=$(cat $J/steps/$s/verifier/reward.json 2>/dev/null)"; done
tail -2 ~/m4t/queue/queue.log | cut -c1-160
