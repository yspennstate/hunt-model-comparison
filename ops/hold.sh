Q=~/m4t/queue; grep -vE '^(cl_opus55_sub|cl_fable_sub) ' $Q/QUEUE > $Q/QUEUE.new && mv $Q/QUEUE.new $Q/QUEUE; grep -c '' $Q/QUEUE; grep -E 'cl_opus55_sub|cl_fable_sub' $Q/queue.log | tail -3
for a in cl_opus55_sub cl_fable_sub; do ls ~/m4t/$a/STARTED 2>/dev/null; done
echo "== fable_nl"; grep cl_fable_nl $Q/queue.log | cut -c1-120; ls ~/m4t/cl_fable_nl/out/; pgrep -af 'harbor(.real)? run -p /home/hunt/m4t/cl_fable_nl' | cut -c1-120
for t in ~/m4t/cl_fable_nl/out/*/*/; do echo "$t $(ls $t/steps 2>/dev/null | tr '\n' ' ')"; done
echo "== result usage adv"; f=$(find ~/m4t/cl_adv_canary/out -path '*s0001/agent/claude-code.txt'); grep '"type":"result"' $f | grep -oE '"modelUsage":\{.{0,900}' | cut -c1-900
grep '"type":"result"' $f | grep -oE '"usage":\{[^}]*\}' | head -2 | cut -c1-400
grep -o '"advisor_message".\{0,300\}' $f | head -1 | cut -c1-300
cat $Q/check_cl.sh | head -30
echo "== gem web"; for d in ~/m4t/gem_*/c; do echo "$d $(grep -rhoE 'search_web|url_context|web_fetch|google_search' $d 2>/dev/null | sort | uniq -c | tr '\n' ' ')"; done
