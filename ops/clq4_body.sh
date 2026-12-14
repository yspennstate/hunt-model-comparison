J=$(ls -dt ~/m4t/cl_fable_sub/out/*/ | head -1)
find $J -type f -newermt "-4 hours" -size +1k 2>/dev/null | xargs ls -t 2>/dev/null | head -60 | while read F; do u=$(grep -oE '"seven_day":\{"utilization":[0-9.]+' "$F" 2>/dev/null | tail -1 | grep -oE '[0-9.]+$'); [ -n "$u" ] && echo "$(date -u -r "$F" +%H:%M)=$u"; done | sort -u | tr '\n' ' '
echo; echo rc=done
