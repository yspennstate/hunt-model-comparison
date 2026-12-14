T=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard
echo ---LAYOUT; ls $T; ls $T/solution 2>/dev/null | head; ls $T/steps/s0001; ls $T/steps/s0001/solution 2>/dev/null
echo ---ORACLE_JOBS
find ~/certq024 ~/c024 -maxdepth 6 -type d -name 'task__*' -path '*op126-v2-hard*' 2>/dev/null | head -5
find ~/certq024 ~/c024 -maxdepth 5 -name 'result.json' -path '*op126*hard*' 2>/dev/null | head -5
echo ---PER_MODULE_LAST_STEP_INSTRUCTION_HEAD
for s in s0025 s0050 s0150 s0300 s0450 s0500 s0525; do echo "== $s"; sed -n '1,200p' $T/steps/$s/instruction.md | grep -v '^\s*$' | cut -c1-300 | head -14; done
echo ---SOLUTION_SIZES
for s in s0001 s0025 s0150 s0450 s0525; do f=$(ls $T/steps/$s/solution/* 2>/dev/null | head -1); [ -n "$f" ] && echo "$s $(wc -l < $f) lines $(basename $f)"; done
