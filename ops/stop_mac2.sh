cd ~/garm || exit 9
for a in arm arm_cx63; do
  [ -d $a ] || continue
  touch $a/STOP; echo "STOP written $a"
  for f in run.pid relay.pid; do
    [ -f $a/$f ] && p=$(cat $a/$f) && echo "$a/$f=$p" && pkill -TERM -P $p 2>/dev/null; kill -TERM $p 2>/dev/null
  done
done
sleep 5
pkill -TERM -f "garm/run_arm" ; pkill -TERM -f "agy_homes/armgem"; pkill -TERM -f "codex-multicalc-20261214"
sleep 3
echo ---left; ps -axo pid,etime,command | grep -E "garm|armgem|codex-multicalc|run_arm" | grep -v grep | head
echo ---gemini; tail -3 arm/steps.tsv 2>/dev/null; cat arm/RESULT.txt 2>/dev/null | head
echo ---cx63; tail -3 arm_cx63/steps.tsv 2>/dev/null; ls arm_cx63 | head -30
