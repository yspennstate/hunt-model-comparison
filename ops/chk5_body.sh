cd ~/zh
echo "== arms alive"; for d in ~/m4t/*/; do a=$(basename $d); p=$(pgrep -f "m4t/$a/" | head -1); [ -n "$p" ] && echo "$a"; done | tr '\n' ' '; echo; ps -eo args | grep -cE "harbor (run|jobs)" 
echo "== op126 rows"; tail -n +2 op126_v2.tsv | wc -l; awk -F'\t' '$1=="s0025"||$1=="s0026"||$1=="s0027"{print $1,$3,$4,$5,$7,$9}' op126_v2.tsv op126_v2_live_tree_partial.tsv
echo "== emptyw"; cut -f1-6 chainF_emptyw.tsv | cut -c1-140; cat chainF_emptyw.pid | xargs -I{} sh -c 'kill -0 {} 2>/dev/null && echo alive || echo done'
echo "== hashes"; echo "copy instr $(cd op126_tree && cat $(ls -d steps/*/ | sed 's#/$#/instruction.md#') | sha256sum | cut -c1-12)"; for d in op126_tree ~/m4t/cx62nu_nl/task ~/m4t/cl_fable_nl/task ~/m4t/cx63u/task ~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard; do echo "tests $(cd $d && find steps -path '*/tests/*' -type f | sort | xargs sha256sum | sha256sum | cut -c1-12) $(echo $d | sed 's#/home/hunt/##')"; done
