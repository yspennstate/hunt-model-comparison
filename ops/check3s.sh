# swarm-conn-checked: no-brain model-comparison test arm (his 05:59 order); not a seat
D=~/m4t/cx63u
echo ---CX63U; python3 ~/m4t/rows.py $D; tail -4 $D/steps.tsv
echo ---OTHER_ORACLE_RUNS
for J in ~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard.prev_20261213T212631/out_oracle/* ~/certq024/work/0000_front_tw5_opchain-op126-v2-hard.prev_20261214T062013/out_oracle/*; do
  T=$(ls -d $J/*__* 2>/dev/null | head -1); [ -z "$T" ] && continue
  echo "== $J" | sed 's#.*/work/##'; n=$(find $T -name reward.json | wc -l); echo "rewards=$n"
  python3 /tmp/m4t_split.py $T s0011 s0048 s0084 s0154 s0318 s0444 s0500 2>&1 | cut -c1-120
done
echo ---AUTH
C=$(docker ps --format '{{.Names}}' | grep -i 'task__7pbk9tb__env' | grep main | head -1)
echo host $(sha256sum ~/.codex-multicalc/auth.json | cut -c1-12)
for p in /tmp/codex-secrets/auth.json /root/.codex/auth.json /home/agent/.codex/auth.json; do docker exec $C sh -c "[ -f $p ] && echo $p \$(sha256sum $p | cut -c1-12)" 2>/dev/null; done
echo ---TOKENS_S0001
cat > /tmp/m4t_tok.py <<'PYEOF'
import json, glob, sys
d = sys.argv[1]
for f in sorted(glob.glob(d + "/sessions/**/*.jsonl", recursive=True)):
    last = None
    for line in open(f, encoding="utf-8", errors="ignore"):
        if '"token_count"' in line:
            try:
                j = json.loads(line); p = j.get("payload", {}); i = p.get("info") or {}
                last = i.get("total_token_usage") or last
            except Exception: pass
    print(f.split("/")[-1][:60], last)
for line in open(d + "/codex.txt", encoding="utf-8", errors="ignore"):
    if "turn.completed" in line: print("codex.txt", line.strip()[:300])
PYEOF
python3 /tmp/m4t_tok.py $(ls -d $D/out/*/task__*/steps/s0001/agent | head -1)
echo ---WAITER
touch ~/m4t/cx62u/STOP_WAIT; sleep 31; pgrep -f cx62u/wait_launch.sh || echo old_waiter_stopped; rm -f ~/m4t/cx62u/STOP_WAIT
cat > ~/m4t/cx62u/wait_launch.sh <<'WEOF'
#!/bin/bash
# 6.2 ultra: canary (2 steps) first, full arm only if canary s0001 reward 1.0. Gates: nets<22, disk>=10 GB free.
# STOP file ~/m4t/cx62u/STOP_WAIT
log() { echo "$(date -u +%FT%TZ) $*" >> ~/m4t/cx62u/wait.log; }
gate() { while [ ! -f ~/m4t/cx62u/STOP_WAIT ]; do N=$(docker network ls -q | wc -l); F=$(df -BG --output=avail / | tail -1 | tr -dc 0-9); [ "$N" -lt 22 ] && [ "$F" -ge 10 ] && return 0; sleep 30; done; return 1; }
gate || exit 0
log "canary launch nets=$(docker network ls -q | wc -l)"; bash ~/m4t_launch.sh cx62x_canary codex gpt-6.2-astra ultra >> ~/m4t/cx62u/wait.log 2>&1
while [ ! -f ~/m4t/cx62x_canary/DONE ]; do [ -f ~/m4t/cx62u/STOP_WAIT ] && exit 0; sleep 20; done
R=$(cat ~/m4t/cx62x_canary/out/*/*__*/steps/s0001/verifier/reward.json 2>/dev/null)
log "canary done s0001=$R"
echo "$R" | grep -q '"reward":1.0' || { log "canary failed; full arm NOT launched"; exit 0; }
gate || exit 0
log "full launch"; bash ~/m4t_launch.sh cx62u codex gpt-6.2-astra ultra >> ~/m4t/cx62u/wait.log 2>&1
WEOF
chmod +x ~/m4t/cx62u/wait_launch.sh; setsid nohup ~/m4t/cx62u/wait_launch.sh >/dev/null 2>&1 < /dev/null & sleep 1
pgrep -f cx62u/wait_launch.sh >/dev/null && echo new_waiter_running
df -h / | tail -1; docker network ls -q | wc -l
