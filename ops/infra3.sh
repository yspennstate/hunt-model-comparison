J=$(ls -d ~/m4t/cx62u/out/*/task__* | tail -1)
python3 -c "
import json,sys
r=json.load(open(sys.argv[1]))
m=r['step_results'][66]['exception_info']['exception_message']
print(m[-900:])
" $J/result.json
echo "== docker events 08:44-08:46Z"
timeout 20 docker events --since 2026-12-14T08:44:30 --until 2026-12-14T08:46:00 2>&1 | grep -vE ' exec_(create|start|die)' | cut -c1-200 | head -40
echo "== who ran docker at that time (bash history / logs mentioning prune or down)"
grep -l "08:45" ~/certq024/*.log 2>/dev/null | head -3
journalctl --user --since "2026-12-14 08:44:30" --until "2026-12-14 08:46:00" 2>/dev/null | head -5
echo "== uptime"; uptime; docker info 2>/dev/null | grep -iE 'server version|containers:|running' | head -4
