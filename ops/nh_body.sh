echo ---OLD_WAITERS
for w in cx62u cx63h; do echo "== $w"; tail -4 ~/m4t/$w/wait.log 2>/dev/null; touch ~/m4t/$w/STOP_WAIT; done
sleep 32
pgrep -af 'wait_launch.sh' | grep -v pgrep || echo no_waiters_alive
ls ~/m4t/cx63h/STARTED 2>/dev/null && echo CX63H_FIRED || echo cx63h_never_fired
echo ---NOHELP_CANARY_SETUP
mkdir -p ~/m4t/cx63n_canary; [ -d ~/m4t/cx63n_canary/task ] || cp -rL ~/m4t/cx63u_canary/task ~/m4t/cx63n_canary/task
ls ~/m4t/cx63n_canary/task/steps; python3 ~/.local/share/nonet/nonet_check.py ~/m4t/cx63n_canary/task 2>&1 | tail -1
cat > ~/m4t/cx63n_canary/wait_launch.sh <<'WEOF'
#!/bin/bash
log() { echo "$(date -u +%FT%TZ) $*" >> ~/m4t/cx63n_canary/wait.log; }
while [ ! -f ~/m4t/cx63n_canary/STOP_WAIT ]; do
  N=$(docker network ls -q | wc -l); F=$(df -BG --output=avail / | tail -1 | tr -dc 0-9)
  if [ "$N" -lt 22 ] && [ "$F" -ge 10 ]; then log "launch nets=$N disk=${F}G"; bash ~/m4t_launch.sh cx63n_canary codex gpt-6.3-astra ultra nohelp >> ~/m4t/cx63n_canary/wait.log 2>&1; exit 0; fi
  sleep 20
done
WEOF
chmod +x ~/m4t/cx63n_canary/wait_launch.sh
setsid nohup ~/m4t/cx63n_canary/wait_launch.sh >/dev/null 2>&1 < /dev/null & sleep 1
pgrep -f cx63n_canary/wait_launch.sh >/dev/null && echo nh_canary_waiter_running
echo "nets=$(docker network ls -q | wc -l) disk=$(df -BG --output=avail / | tail -1)"
