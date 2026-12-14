W=$(ls -d ~/certq024/work/*op126-v2-hard* 2>/dev/null | grep -v prev | head -1); echo "W=$W"
T=$(ls -d $W/out_oracle/*/*__* 2>/dev/null | head -1); echo "T=$T"
prev=""
for s in s0038 s0039 s0040 s0041 s0042 s0043 s0044 s0045 s0048 s0049 s0050; do
  f=$(ls $T/steps/$s/verifier/reward.* 2>/dev/null | head -1); [ -n "$f" ] || { echo "$s none"; continue; }
  m=$(stat -c %Y $f); p=$(ls $T/steps/$(printf 's%04d' $((10#${s#s}-1)))/verifier/reward.* 2>/dev/null | head -1)
  pm=$( [ -n "$p" ] && stat -c %Y $p || echo $m ); echo "$s wall=$((m-pm))s"
done
echo "== subp checks"; grep -E "check subp|launch (cl_opus55_sub|cl_fable_sub)" ~/m4t/queue/queue.log | tail -4 | cut -c1-140
for a in subp_canary subp_canaryf; do cat ~/m4t/queue/CHECK_$a 2>/dev/null | tail -3; ls ~/m4t/$a/DONE 2>/dev/null; done
