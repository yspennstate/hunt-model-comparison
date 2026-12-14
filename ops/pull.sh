# prints each arm's small result files between markers; pull.py on the laptop splits them into data/<arm>/
for A in cx63u cx62u cx63h cx63nu cx63nx cx63nh cx62nu cx62nx cx62nh cl_opus55m cl_opus55h cl_fable cl_fableh cl_canary cl_canaryf cl_opus55m_nl cl_fable_nl cx63nu_nl cx62nu_nl cl_opus55_adv cx63u_nl cx62u_nl subp_canary subp_canaryf cl_opus55_sub cl_fable_sub cl_adv_canary cl_sub_canary cx62x_canary cx63u_canary cx63n_canary2 cx63n_canary3; do
  D=~/m4t/$A; [ -d $D/out ] || continue
  python3 ~/m4t/rows.py $D >/dev/null 2>&1
  TID=$(ls -d $D/out/*/*__* 2>/dev/null | head -1 | sed 's#.*__##')
  for f in steps.tsv netprobe.txt STARTED DONE CUT_INFRA; do
    [ -f $D/$f ] && { echo "=====FILE $A/$f"; cat $D/$f; }
  done
  if [ -f $D/docker_stats.tsv ] && [ -n "$TID" ]; then
    echo "=====FILE $A/docker_stats.tsv"; grep -i "$TID" $D/docker_stats.tsv
  fi
done
[ -f ~/m4t/host/load.tsv ] && { echo "=====FILE host/load.tsv"; cat ~/m4t/host/load.tsv; }
[ -f ~/m4t/cx62u/wait.log ] && { echo "=====FILE cx62u/wait.log"; cat ~/m4t/cx62u/wait.log; }
# Gemini arms (claude-bf0643d9's driver): the newest non-aborted nolim trial, raw
for G in gem_neonhigh gem_neonxh gem_best gem_carbonxh; do
  T=$(ls -d ~/m4t/$G/nolim[0-9]*/ 2>/dev/null | grep -v ABORTED | sort -V | tail -1); T=${T%/}; [ -n "$T" ] || continue
  for f in steps.tsv RESULT.txt tokens.tsv retry_log swap_v5.log INFRA.txt; do [ -f $T/$f ] && { echo "=====FILE ${G}_raw/$f"; cat $T/$f; }; done
  for GL in $(find ~/m4t/$G ~/m4t/gem -maxdepth 4 -name nonet_tool_guard.log -path "*$G*" 2>/dev/null | head -2); do echo "=====FILE ${G}_raw/guard_web.txt"; grep -iE "web|url|http|search" $GL | tail -200; done
done
echo "=====END"
