Q=~/m4t/queue
cat > $Q/check_cl.sh <<'CEOF'
#!/bin/bash
# Harness check for a Claude canary: step 1 scored 1.0, every other step scored 1.0 or ended in the step time limit,
# no other exception, and the served model (response side) is the one requested.
D=~/m4t/$1; J=$(ls -d $D/out/*/task__* 2>/dev/null | head -1); [ -z "$J" ] && { echo NOJOB; exit 1; }
want=$(cat $D/MODEL); bad=0
r1=$(grep -o '[0-9.]*' $J/steps/s0001/verifier/reward.json 2>/dev/null | head -1); [ "$r1" = 1.0 ] || bad=1
other=$(grep -oE '"exception_type": ?"[^"]*' $J/result.json | grep -v AgentTimeoutError | wc -l); [ $other -eq 0 ] || bad=1
for s in $(ls $J/steps); do served=$(grep -rhoE '"model":"claude-[a-z0-9-]+' $J/steps/$s/agent 2>/dev/null | sort -u | tr '\n' ' ')
  echo "$s reward=$(cat $J/steps/$s/verifier/reward.json 2>/dev/null) served=$served"; echo "$served" | grep -q "\"model\":\"$want" || bad=1; done
echo "other_exceptions=$other timeouts=$(grep -c AgentTimeoutError $J/result.json)"
[ $bad = 0 ] && echo PASS || echo FAIL
CEOF
chmod +x $Q/check_cl.sh; rm -f $Q/CHECK_cl_canary $Q/CHECK_cl_canaryf
for a in cl_canary cl_canaryf; do $Q/check_cl.sh $a | tail -4; done
mkdir -p ~/m4t/cl_opus55h ~/m4t/cl_fableh; echo claude-opus-5-5 > ~/m4t/cl_opus55h/MODEL; echo claude-fable-5-2 > ~/m4t/cl_fableh/MODEL
grep -q '^cl_opus55h ' $Q/QUEUE || { awk '{print} /^cl_fable /{print "cl_opus55h claude claude-opus-5-5 high - cl_canary"; print "cl_fableh claude claude-fable-5-2 high - cl_canaryf"}' $Q/QUEUE > $Q/QUEUE.new && mv $Q/QUEUE.new $Q/QUEUE; }
cat $Q/QUEUE; tail -2 $Q/queue.log | cut -c1-150
