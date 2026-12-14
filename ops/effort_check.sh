T=$(ls -d ~/m4t/cx63u_canary/out/2026-*/task__* | head -1)
echo EFFORT_CHECK
grep -rhoE '"(reasoning_effort|model_reasoning_effort|effort)":"[a-z]+"' $T/agent/sessions | sort | uniq -c | head
grep -rhoE '"model":"[^"]+"' $T/agent/sessions | sort | uniq -c | head -3
