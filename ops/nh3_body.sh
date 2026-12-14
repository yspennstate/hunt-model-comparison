D=~/m4t/cx63n_canary2; J=$(ls -d $D/out/*/*__* | head -1)
for s in $(ls $J/steps); do
  r=$(grep -o '[0-9.]*' $J/steps/$s/verifier/reward.json 2>/dev/null | head -1)
  k=$(ls $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | wc -l)
  sa=$(cat $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | grep -c SubAgentActivity)
  sm=$(cat $J/steps/$s/agent/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | grep -o spawn_agent | wc -l)
  echo "$s reward=${r:-pending} rollouts=$k subagent=$sa spawn_mentions=$sm"
done
echo "--- with-helper reference cx63u s0001:"; J2=$(ls -d ~/m4t/cx63u/out/*/*__* | head -1); ls $J2/steps/s0001/agent/sessions/*/*/*/rollout-*.jsonl | wc -l; cat $J2/steps/s0001/agent/sessions/*/*/*/rollout-*.jsonl | grep -o spawn_agent | wc -l
