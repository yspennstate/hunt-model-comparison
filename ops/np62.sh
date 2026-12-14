# swarm-conn-checked: no-brain model-comparison test arm (his 05:59 order); not a seat
set -- cx62u
A=${1:-cx63u}; D=~/m4t/$A
TID=$(ls -d $D/out/*/task__* | head -1 | sed 's#.*/task__##')
C=$(docker ps --format '{{.Names}}' | grep -i "task__${TID}__env" | grep main | head -1)
echo "arm=$A trial=$TID container=$C"
docker ps --format '{{.Names}}' | grep -i "$TID"
if [ -n "$C" ]; then
docker exec $C sh -c 'id -un; getent hosts chatgpt.com auth.openai.com api.anthropic.com example.com pypi.org;
 (curl -sS -m 8 -o /dev/null -w "model_host=%{http_code}\n" https://chatgpt.com/ 2>&1 | tail -1);
 if curl -sS -m 8 -o /dev/null https://example.com/ 2>/dev/null; then echo EXAMPLE_REACHED_BAD; else echo example_blocked_ok; fi;
 if curl -sS -m 8 -o /dev/null https://pypi.org/ 2>/dev/null; then echo PYPI_REACHED_BAD; else echo pypi_blocked_ok; fi;
 if curl -sS -m 8 -o /dev/null https://github.com/ 2>/dev/null; then echo GITHUB_REACHED_BAD; else echo github_blocked_ok; fi' 2>&1 | tee $D/netprobe.txt
fi
echo ---EFFORT; grep -rhoE '"(reasoning_effort|model_reasoning_effort|effort)":"[a-z]+"' $D/out 2>/dev/null | sort | uniq -c | head -5
grep -rhoE 'reasoning effort: [a-z]+|model: gpt-[0-9a-z.-]+' $D/out 2>/dev/null | sort | uniq -c | head -5
echo ---ROWS; python3 ~/m4t/rows.py $D; tail -3 $D/steps.tsv
echo ---STATS; wc -l < $D/docker_stats.tsv; tail -2 $D/docker_stats.tsv
docker network ls -q | wc -l; df -h / | tail -1
