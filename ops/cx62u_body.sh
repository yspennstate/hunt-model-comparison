mkdir -p ~/m4t/cx62u; [ -d ~/m4t/cx62u/task ] || cp -rL ~/m4t/cx62x/task ~/m4t/cx62u/task
cat > ~/m4t/cx62u/wait_launch.sh <<'WEOF'
#!/bin/bash
# waits for docker networks < 22, then launches the 6.2 ultra arm once; STOP file ~/m4t/cx62u/STOP_WAIT
while [ ! -f ~/m4t/cx62u/STOP_WAIT ]; do
  N=$(docker network ls -q | wc -l)
  if [ "$N" -lt 22 ]; then echo "$(date -u +%FT%TZ) nets=$N launching" >> ~/m4t/cx62u/wait.log; bash ~/m4t_launch.sh cx62u codex gpt-6.2-astra ultra >> ~/m4t/cx62u/wait.log 2>&1; exit 0; fi
  sleep 30
done
WEOF
chmod +x ~/m4t/cx62u/wait_launch.sh
if pgrep -f 'cx62u/wait_launch.sh' >/dev/null; then echo waiter_already; else setsid nohup ~/m4t/cx62u/wait_launch.sh >/dev/null 2>&1 < /dev/null & sleep 1; echo waiter_started; fi
echo "steps_diff_vs_cx63u=$(diff -rq ~/m4t/cx62u/task/steps ~/m4t/cx63u/task/steps | wc -l) nets=$(docker network ls -q | wc -l)"
grep -c 'chatgpt.com' ~/m4t/cx62u/task/task.toml
