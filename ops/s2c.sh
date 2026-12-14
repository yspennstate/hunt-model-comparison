T=~/m4t/cl_canary/task/task.toml; sed -n '1,30p' $T | cut -c1-140
grep -rhoE 'claude [^"]{0,40}--effort[^"]{0,20}|CLAUDE_CODE_EFFORT_LEVEL[^"]{0,20}' ~/m4t/cl_canary/out/*/task__*/steps/s0001/agent/setup ~/m4t/cl_canary/out/*/task__*/steps/s0001/agent/*.txt ~/m4t/cl_canary/harbor.log 2>/dev/null | sort | uniq -c | head -5
ls ~/m4t/cl_canary/out/*/task__*/steps/s0001/agent/setup 2>/dev/null | head; grep -rl effort ~/m4t/cl_canary/out/*/task__*/ 2>/dev/null | head -5
J=$(ls -d ~/m4t/cx63u/out/*/task__* | head -1); grep -oE '"exception_type": ?"[^"]*' $J/result.json | sort | uniq -c
