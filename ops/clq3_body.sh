for a in cl_fable_nl cl_opus55m_nl cl_fable_sub cl_opus55_adv; do
J=$(ls -dt ~/m4t/$a/out/*/ 2>/dev/null | head -1); T=$(ls -dt $J/*/ | head -1)
F=$(grep -rl rate_limit_event $T 2>/dev/null | xargs ls -t 2>/dev/null | head -1)
echo "== $a $(date -u -r $F +%H:%MZ)"
grep -oE '"type":"rate_limit_event"[^}]*\}?[^}]{0,300}' $F | tail -1 | sed -E 's/"(session_id|uuid)":"[^"]*"//g' | cut -c1-330
grep -c '"api_error_status":429\|"status":429\|Error: 429' $F
done
