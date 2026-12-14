for a in cl_adv_canary cl_sub_canary; do D=~/m4t/$a; echo "== $a started=$(cat $D/STARTED 2>/dev/null) done=$(ls $D/DONE 2>/dev/null)"
 grep -o 'reasoning_effort=max.*-e docker' $D/run.sh | cut -c1-200
 T=$(ls -d $D/out/*/*/ 2>/dev/null | head -1); echo "trial=$T"
 grep -rhoE -- '--settings [^ ]+|--effort [a-z]+|--advisor[^ ]*' $T 2>/dev/null | sort | uniq -c | head
 find $T -name 'settings.json' 2>/dev/null | head -2 | xargs -r cat 2>/dev/null | head -c 300; echo
 for f in $(find $T -name 'claude-code.txt' 2>/dev/null); do echo "-- $f"; grep -o '"model":"[a-z0-9-]*"' $f | sort | uniq -c; grep -oE '"name":"(Agent|Task|Advisor|advisor)[A-Za-z_]*"' $f | sort | uniq -c; grep -oiE 'advisor[a-z_]{0,20}' $f | sort | uniq -c | head -5; done
 for r in $(find $T -name 'reward.txt' 2>/dev/null); do echo "$r $(cat $r)"; done | head -4
 grep -h exception_type $(find $T -name result.json) 2>/dev/null | head -3
done
