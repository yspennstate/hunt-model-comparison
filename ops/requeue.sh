Q=~/m4t/queue
echo 24 > $Q/NETMAX
for a in cx62u cl_opus55h cx63nh cx63nx; do echo "verifier network could not be created at 08:45:14Z (docker address pools exhausted, box-wide); steps before it are valid, the run length is a lower bound" > ~/m4t/$a/CUT_INFRA; done
fix() { awk '/^\[/{sec=$0} /^timeout_sec = / && (sec=="[agent]" || sec=="[steps.agent]"){print "timeout_sec = 86400.0"; next} {print}' $1 > $1.new && mv $1.new $1; }
for a in cx63u_nl cx62u_nl; do mkdir -p ~/m4t/$a; [ -d ~/m4t/$a/task ] || cp -rL ~/m4t/cx63u_nolimit_task ~/m4t/$a/task; done
for a in subp_canary subp_canaryf; do mkdir -p ~/m4t/$a; [ -d ~/m4t/$a/task ] || { cp -rL ~/m4t/cl_canary/task ~/m4t/$a/task; fix ~/m4t/$a/task/task.toml; }; done
echo claude-opus-5-5 > ~/m4t/subp_canary/MODEL; echo claude-fable-5-2 > ~/m4t/subp_canaryf/MODEL
for a in cl_opus55_sub cl_fable_sub; do mkdir -p ~/m4t/$a; [ -d ~/m4t/$a/task ] || cp -rL ~/m4t/cl_nolimit_task ~/m4t/$a/task; done
echo claude-opus-5-5 > ~/m4t/cl_opus55_sub/MODEL; echo claude-fable-5-2 > ~/m4t/cl_fable_sub/MODEL
# the subp check: harness check plus at least one Agent tool call and the helper model among served models
cat > $Q/check_subp.sh <<'CK'
#!/bin/bash
D=~/m4t/$1; r=$(~/m4t/queue/check_cl.sh $1); echo "$r" | head -8
J=$(ls -d $D/out/*/task__* | head -1)
ag=$(grep -rhoE '"name":"(Agent|Task)"' $J/steps/*/agent/claude-code.txt 2>/dev/null | wc -l)
sv=$(grep -rhoE '"claude-sonnet-5-5":\{"inputTokens"' $J/steps/*/agent/claude-code.txt 2>/dev/null | wc -l)
echo "agent_calls=$ag sonnet_in_modelUsage=$sv"
[ "$(echo "$r" | tail -1)" = PASS ] && [ $ag -gt 0 ] && [ $sv -gt 0 ] && echo PASS || echo FAIL
CK
chmod +x $Q/check_subp.sh
for a in cx63u_nl cx62u_nl subp_canary subp_canaryf cl_opus55_sub cl_fable_sub; do T=~/m4t/$a/task; echo "$a steps=$(ls $T/steps | wc -l) lim=$(grep -c '^timeout_sec = 86400.0' $T/task.toml) $(grep -m1 allowed_hosts $T/task.toml | cut -c17-60) $(python3 ~/.local/share/nonet/nonet_check.py $T | tail -1 | cut -c1-14)"; done
grep -vE '^(cx63u_nl|cx62u_nl|subp_canary|subp_canaryf|cl_opus55_sub|cl_fable_sub) ' $Q/QUEUE > $Q/Q.body
{ grep '^cl_opus55m_nl ' $Q/Q.body
  echo "subp_canary claude claude-opus-5-5 max subp:claude-sonnet-5-5 -"
  echo "subp_canaryf claude claude-fable-5-2 max subp:claude-sonnet-5-5 -"
  echo "cx63u_nl codex gpt-6.3-astra ultra - -"
  echo "cx62u_nl codex gpt-6.2-astra ultra - -"
  grep -v '^cl_opus55m_nl ' $Q/Q.body
  echo "cl_opus55_sub claude claude-opus-5-5 max subp:claude-sonnet-5-5 subp_canary"
  echo "cl_fable_sub claude claude-fable-5-2 max subp:claude-sonnet-5-5 subp_canaryf"; } > $Q/QUEUE.new && mv $Q/QUEUE.new $Q/QUEUE
awk '{print $1}' $Q/QUEUE | while read a; do [ -f ~/m4t/$a/STARTED ] || echo "waiting: $a"; done
