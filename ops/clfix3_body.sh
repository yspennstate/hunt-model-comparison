D=~/m4t/cl_opus55m; echo "started=$(cat $D/STARTED 2>/dev/null) done=$(cat $D/DONE 2>/dev/null)"
P=$(pgrep -f "harbor(.real)? run -p $D/task" | head -1); echo "pid=$P"
if [ -n "$P" ]; then kill -TERM $P; for i in $(seq 1 12); do pgrep -f "harbor(.real)? run -p $D/task" >/dev/null || break; sleep 5; done; fi
if ! pgrep -f "harbor(.real)? run -p $D/task" >/dev/null; then
  if [ -f $D/STARTED ]; then echo "infra: built from the Codex task (allowlist chatgpt.com); stopped by c833 at start" > $D/EXCLUDED; mv $D ${D}_infra2; mkdir -p $D; echo claude-opus-5-5 > $D/MODEL; else rm -rf $D/task; fi
  cp -rL ~/m4t/cl/task $D/task; echo "steps=$(ls $D/task/steps | wc -l) $(grep -m1 allowed_hosts $D/task/task.toml)"; fi
grep -E 'cl_' ~/m4t/queue/queue.log | tail -3 | cut -c1-150
