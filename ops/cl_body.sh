Q=~/m4t/queue
for c in cl_canary cl_canaryf; do mkdir -p ~/m4t/$c; [ -d ~/m4t/$c/task ] || cp -rL ~/m4t/cl_canary/task ~/m4t/$c/task; ls ~/m4t/$c/task/steps | tr '\n' ' '; python3 ~/.local/share/nonet/nonet_check.py ~/m4t/$c/task | tail -1; done
grep -c 'claude-code@2.1.346' ~/m4t/cl/task/environment/Dockerfile
cat > $Q/check_cl.sh <<'CEOF'
#!/bin/bash
# PASS when every step scored 1.0 and the served model (response side) matches the request.
D=~/m4t/$1; J=$(ls -d $D/out/*/*__* 2>/dev/null | head -1); [ -z "$J" ] && { echo NOJOB; exit 1; }
want=$(cat $D/MODEL 2>/dev/null); bad=0; n=0
for s in $(ls $J/steps); do n=$((n+1)); r=$(grep -o '[0-9.]*' $J/steps/$s/verifier/reward.json 2>/dev/null | head -1)
  served=$(grep -rhoE '"model":"claude-[a-z0-9-]+' $J/steps/$s/agent 2>/dev/null | sort | uniq -c | tr '\n' ' ')
  echo "$s reward=$r served=$served"; [ "$r" != 1.0 ] && [ "$r" != 1 ] && bad=1
  echo "$served" | grep -q "$want" || bad=1; done
[ $n -ge 2 ] && [ $bad = 0 ] && echo PASS || echo FAIL
CEOF
chmod +x $Q/check_cl.sh; ln -sf $Q/check_nohelp.sh $Q/check_cx63n.sh
echo claude-opus-5-5 > ~/m4t/cl_canary/MODEL; echo claude-fable-5-2 > ~/m4t/cl_canaryf/MODEL
mkdir -p ~/m4t/cl_opus55m ~/m4t/cl_fable; echo claude-opus-5-5 > ~/m4t/cl_opus55m/MODEL; echo claude-fable-5-2 > ~/m4t/cl_fable/MODEL
sed -i 's#\$Q/check_nohelp.sh \$dep#$Q/check_${dep%%_*}.sh $dep#' $Q/run_queue.sh; grep -c 'check_${dep%%_*}' $Q/run_queue.sh
{ printf '%s\n' "cl_canary claude claude-opus-5-5 max - -" "cl_canaryf claude claude-fable-5-2 max - -" "cl_opus55m claude claude-opus-5-5 max - cl_canary" "cl_fable claude claude-fable-5-2 max - cl_canaryf"; grep -v '^cx63n_canary3' $Q/QUEUE; } > $Q/QUEUE.new && mv $Q/QUEUE.new $Q/QUEUE; cat $Q/QUEUE
kill $(cat $Q/PID); sleep 2; setsid nohup $Q/run_queue.sh >/dev/null 2>&1 < /dev/null & sleep 3; tail -2 $Q/queue.log | cut -c1-150
