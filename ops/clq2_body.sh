for a in cl_fable_nl cl_opus55m_nl; do
J=$(ls -dt ~/m4t/$a/out/*/ 2>/dev/null | head -1); T=$(ls -dt $J/*/ | head -1)
echo "== $a"
grep -rhoE '"(type|message)":"[^"]{0,140}(rate|limit|overload|429)[^"]{0,120}"' $T 2>/dev/null | tail -3 | cut -c1-260
grep -rhoE 'resets?[^"]{0,80}' $T 2>/dev/null | tail -2 | cut -c1-160
done
