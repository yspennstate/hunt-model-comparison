# usage: launch.sh <arm> <agent> <model> <effort> ; arm dir ~/m4t/<arm>
set -u
A=$1; AG=$2; M=$3; E=$4; D=~/m4t/$A
# 5th arg "nohelp": Codex without its own helper agents (his 08:55 mail). multi_agent=false alone does not stop
# spawn_agent in 0.177.3; max_threads=0 is refused and hide_spawn_agent did nothing (canary2, 14 Dec).
NH=${5:-}
XCFG=""
# codex-rs collab_tools_enabled(): V2/V3 helper tools are off when features.multi_agent_v2.disable_native_tools is true
MAV2=""; [ "$NH" = nohelp ] && MAV2=',"multi_agent_v2":{"enabled":false,"disable_native_tools":true}'
cd $D || exit 9
nets=$(docker network ls -q | wc -l); echo "nets_before=$nets"; NETMAX=$(cat ~/m4t/queue/NETMAX 2>/dev/null || echo 22); [ $nets -ge $NETMAX ] && { echo REFUSE_NETS; exit 8; }
if [ -f $D/STARTED ] && [ ! -f $D/DONE ]; then echo "REFUSE: $D is live (STARTED, no DONE); not wiping it"; exit 4; fi
if [ -f $D/DONE ] && [ "${M4T_RERUN:-}" != yes ]; then echo "REFUSE: $D already holds a finished run; set M4T_RERUN=yes to wipe it"; exit 4; fi
if pgrep -f "harbor(.real)? run -p $D/task" >/dev/null; then echo "REFUSE: a harbor run on $D/task is alive"; exit 4; fi
rm -rf $D/out $D/DONE $D/STARTED $D/docker_stats.tsv $D/netprobe.txt; mkdir -p $D/out
if [ "$AG" = codex ]; then
cat > $D/run.sh <<EOF
#!/bin/bash
cd $D
echo "start \$(date -u +%FT%TZ)" > $D/STARTED
CODEX_AUTH_JSON_PATH=/home/hunt/.codex-multicalc/auth.json env -u OPENAI_API_KEY ~/.local/bin/harbor run -p $D/task -a codex -m openai/$M --ak version=0.177.3 --ak disable_web_search=true --ak 'config={"model_reasoning_effort":"$E","service_tier":"default","features":{"fast_mode":false,"ultrafast_mode":false,"multi_agent":false$MAV2}$XCFG}' -e docker -n 1 -o $D/out > $D/harbor.log 2>&1
echo "rc=\$? \$(date -u +%FT%TZ)" > $D/DONE
EOF
else
# 5th arg for Claude (his 10:30 mail): adv:<model> = Claude Code's advisor tool backed by <model>;
# sub:<model> = helper subagents forced to <model>; "-" = plain (Agent tool available, same model, rarely used).
CX=""
case "$NH" in
  adv:*) CX="--ae CLAUDE_CODE_ENABLE_EXPERIMENTAL_ADVISOR_TOOL=1 --ak 'config={\"advisorModel\":\"${NH#adv:}\"}'" ;;
  sub:*) CX="--ae CLAUDE_CODE_SUBAGENT_MODEL=${NH#sub:} --ae CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1" ;;
  # subp: the same helper, plus one neutral sentence telling the model it exists (in the 2-step check, Opus never
  # spawned a helper on its own, so sub: alone ran as a plain arm).
  subp:*) CX="--ae CLAUDE_CODE_SUBAGENT_MODEL=${NH#subp:} --ae CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1 --ak 'append_system_prompt=A helper agent running a smaller model is available through the Agent tool. You may hand it parts of a step, for example a computation or a check, and use its answer.'" ;;
esac
cat > $D/run.sh <<EOF
#!/bin/bash
cd $D
echo "start \$(date -u +%FT%TZ)" > $D/STARTED
set -a; . ~/m4t/claude_main.env; set +a
env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN ~/.local/bin/harbor run -p $D/task -a claude-code -m anthropic/$M --ak version=2.1.346 --ak reasoning_effort=$E $CX -e docker -n 1 -o $D/out > $D/harbor.log 2>&1
echo "rc=\$? \$(date -u +%FT%TZ)" > $D/DONE
EOF
fi
chmod +x $D/run.sh
cat > $D/sampler.sh <<EOF
#!/bin/bash
while [ ! -f $D/DONE ]; do
  docker stats --no-stream --format '{{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' 2>/dev/null | grep -E '__env' | sed "s/^/\$(date -u +%FT%TZ)\t/" >> $D/docker_stats.tsv
  sleep 15
done
EOF
chmod +x $D/sampler.sh
setsid nohup $D/run.sh > /dev/null 2>&1 < /dev/null &
setsid nohup $D/sampler.sh > /dev/null 2>&1 < /dev/null &
sleep 100
echo ---harbor; tail -5 $D/harbor.log | cut -c1-250
C=""; for i in $(seq 1 15); do TID=$(ls -d $D/out/*/task__* 2>/dev/null | head -1 | sed 's#.*/task__##'); [ -n "$TID" ] && C=$(docker ps --format '{{.Names}}' | grep -iE "^task__${TID}__env" | grep main | head -1); [ -n "$C" ] && break; sleep 10; done
echo "trial=$TID"
[ -z "$C" ] && { echo NO_OWN_CONTAINER; tail -20 $D/harbor.log | cut -c1-250; exit 3; }
echo "container=$C"
docker exec $C sh -c 'cat /etc/resolv.conf | head -3; getent hosts chatgpt.com api.anthropic.com; (curl -sS -m 8 -o /dev/null -w "model_host=%{http_code}\n" https://chatgpt.com/ || echo model_host_FAIL); (curl -sS -m 8 -o /dev/null -w "example=%{http_code}\n" https://example.com/ && echo EXAMPLE_REACHED_BAD) || echo example_blocked_ok; (curl -sS -m 8 -o /dev/null https://pypi.org/ && echo PYPI_REACHED_BAD) || echo pypi_blocked_ok' 2>&1 | tee $D/netprobe.txt
ls $D/out; find $D/out -name "*.txt" -path "*agent*" | head -3
