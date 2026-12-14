J=$(ls -d ~/m4t/cl_canary/out/*/task__* | head -1); S=$J/steps/s0002
ls $S $S/agent $S/verifier; cat $S/verifier/*.txt 2>/dev/null | tail -15 | cut -c1-200
grep -hoE '"(stop_reason|subtype|is_error|duration_ms|num_turns)":[^,]*' $S/agent/claude-code.txt 2>/dev/null | tail -6
tail -c 1500 $S/agent/claude-code.txt | tr -d '\000' | cut -c1-1500; echo
cat $J/steps/s0002/exception.txt 2>/dev/null | tail -5; grep -iE 'timeout|timed out' $J/result.json $S/*.json 2>/dev/null | head -3 | cut -c1-200
grep -o '"usage":{[^}]*}' $S/agent/claude-code.txt | tail -1
