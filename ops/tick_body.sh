cd ~/zh; echo "ext rows $(($(wc -l < chainF_ext_f10_f25.tsv)-1)) alive=$(kill -0 $(cat chainF_ext.pid) 2>/dev/null && echo y || echo n); op126_v2 $(tail -1 op126_v2.tsv | cut -f2); op168 $(tail -1 op168_v2.tsv 2>/dev/null | cut -f2)"
J=$(ls -dt ~/m4t/cl_fable_sub/out/*/ | head -1)
find $J -type f -newermt "-25 minutes" -size +1k 2>/dev/null | xargs ls -t 2>/dev/null | head -20 | while read F; do u=$(grep -oE '"seven_day":\{"utilization":[0-9.]+' "$F" 2>/dev/null | tail -1 | grep -oE '[0-9.]+$'); [ -n "$u" ] && echo "$(date -u -r "$F" +%H:%M)=$u"; done | sort -u | tr '\n' ' '
