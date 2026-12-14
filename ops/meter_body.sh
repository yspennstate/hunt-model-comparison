f=$(find ~/m4t -name 'rollout-*.jsonl' -mmin -20 2>/dev/null | xargs ls -t 2>/dev/null | head -1)
echo file=$(echo $f | sed 's#.*/m4t/##' | cut -c1-80)
grep -o '"primary":{[^}]*}' "$f" | tail -1
date -u +%H:%MZ
