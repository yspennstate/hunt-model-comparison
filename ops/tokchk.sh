J=$(ls -d ~/m4t/cl_canary/out/*/task__* | head -1); A=$J/steps/s0001/agent
grep '"type":"result"' $A/claude-code.txt | grep -oE '"(usage|modelUsage)":\{[^}]*\}' | head -2 | cut -c1-400
S=$(ls $A/sessions/projects/-app/*.jsonl | head -1); grep -c '"usage"' $S; grep -o '"output_tokens":[0-9]*' $S | tail -5 | tr '\n' ' '; echo
grep -o '"output_tokens":[0-9]*' $A/claude-code.txt | tail -5 | tr '\n' ' '; echo
J3=$(ls -d ~/m4t/cl_opus55m/out/*/task__* | head -1); ls -la $J3/steps/s0001/agent | head; grep -oE '"exception_(type|message)": ?"[^"]{0,90}' $J3/result.json; tail -c 400 $J3/steps/s0001/agent/claude-code.txt 2>/dev/null; cat ~/m4t/cl_opus55m/DONE; grep -E 'cl_' ~/m4t/queue/queue.log | tail -4 | cut -c1-150
