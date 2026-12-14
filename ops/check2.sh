D=~/m4t/cx63u
echo ---XHIGH_FILES
grep -rl '"reasoning_effort":"xhigh"' $D/out | sed "s#$D/##" | head
F=$(grep -rl '"reasoning_effort":"xhigh"' $D/out | head -1)
[ -n "$F" ] && grep -o '.\{200\}"reasoning_effort":"xhigh".\{200\}' "$F" | head -2
echo ---ULTRA_FILES
grep -rl '"reasoning_effort":"ultra"' $D/out | sed "s#$D/##" | head -4
U=$(grep -rl '"reasoning_effort":"ultra"' $D/out | head -1)
[ -n "$U" ] && grep -o '.\{150\}"reasoning_effort":"ultra".\{150\}' "$U" | head -1
echo ---CMDLINE
ps -eo args | grep -E 'codex (exec|e) ' | grep -v grep | cut -c1-400 | head -3
echo ---DIFF_VS_CERT
diff -rq ~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard/steps $D/task/steps > /tmp/m4t_diff.txt 2>&1
echo "diff_lines=$(wc -l < /tmp/m4t_diff.txt)"; head -4 /tmp/m4t_diff.txt
grep -c 'task.toml' /tmp/m4t_diff.txt; grep -v 'task.toml' /tmp/m4t_diff.txt | head -3
echo ---DISK
du -sh $D/out; python3 ~/m4t/rows.py $D; df -h / | tail -1; docker network ls -q | wc -l
echo ---AUTH_MOUNT
grep -rhoE 'auth\.json[^"]{0,80}' $D/out/*/task__*/trial.log 2>/dev/null | sort -u | head -3
docker inspect task__7pbk9tb__env-main-1 --format '{{range .Mounts}}{{.Source}} -> {{.Destination}} {{.RW}}{{"\n"}}{{end}}' 2>/dev/null | head -8
