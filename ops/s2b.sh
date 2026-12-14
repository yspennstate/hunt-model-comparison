J=$(ls -d ~/m4t/cl_canary/out/*/task__* | head -1)
tail -6 $J/steps/s0002/verifier/test-stdout.txt | cut -c1-200
grep -oE '"(exception_type|exception_message|started_at|finished_at|step_name)": ?"[^"]{0,140}' $J/result.json | head -30
grep -n 'timeout' ~/m4t/cl_canary/task/task.toml | head
