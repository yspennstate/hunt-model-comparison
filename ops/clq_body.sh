for a in cl_fable_nl cl_fable_sub; do
J=$(ls -dt ~/m4t/$a/out/*/ 2>/dev/null | head -1)
echo "== $a job $(basename $J)"
N=$(find $J -type f -newermt "-10 minutes" 2>/dev/null | wc -l); echo "files written in last 10 min: $N"
L=$(find $J -type f -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1); echo "newest: $(date -u -d @${L%% *} +%H:%M:%SZ) ${L#* }" | sed "s#$HOME#~#" | cut -c1-200
T=$(ls -dt $J/*/ 2>/dev/null | head -1); [ -n "$T" ] && grep -hoiE "rate.?limit|usage limit|overloaded|429|retry|error[^\"]{0,40}" $(find $T -newermt "-60 minutes" -type f -name "*.txt" -o -newermt "-60 minutes" -name "*.jsonl" 2>/dev/null | head -20) 2>/dev/null | sort | uniq -c | sort -rn | head -5
done
docker ps --format '{{.Names}} {{.Status}}' | grep -iE "fable" | head -6
