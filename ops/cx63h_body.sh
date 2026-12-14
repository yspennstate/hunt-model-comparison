mkdir -p ~/m4t/cx63h; [ -d ~/m4t/cx63h/task ] || cp -rL ~/m4t/cx63u/task ~/m4t/cx63h/task
echo "steps_diff=$(diff -rq ~/m4t/cx63h/task/steps ~/m4t/cx63u/task/steps | wc -l)"
cat > ~/m4t/cx63h/wait_launch.sh <<'WEOF'
#!/bin/bash
# 6.3 high arm: launches once when docker networks < 22 and disk >= 10 GB free. STOP file ~/m4t/cx63h/STOP_WAIT
log() { echo "$(date -u +%FT%TZ) $*" >> ~/m4t/cx63h/wait.log; }
while [ ! -f ~/m4t/cx63h/STOP_WAIT ]; do
  N=$(docker network ls -q | wc -l); F=$(df -BG --output=avail / | tail -1 | tr -dc 0-9)
  if [ "$N" -lt 22 ] && [ "$F" -ge 10 ]; then log "launch nets=$N disk=${F}G"; bash ~/m4t_launch.sh cx63h codex gpt-6.3-astra high >> ~/m4t/cx63h/wait.log 2>&1; exit 0; fi
  sleep 30
done
WEOF
chmod +x ~/m4t/cx63h/wait_launch.sh
pgrep -f cx63h/wait_launch.sh >/dev/null && echo waiter_already || { setsid nohup ~/m4t/cx63h/wait_launch.sh >/dev/null 2>&1 < /dev/null & sleep 1; echo waiter_started; }
