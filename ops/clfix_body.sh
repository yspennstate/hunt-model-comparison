for t in cx63u cl cl_canary cl_fable; do echo "$t steps=$(ls ~/m4t/$t/task/steps 2>/dev/null | wc -l) hosts=$(grep -m1 allowed_hosts ~/m4t/$t/task/task.toml) pin=$(grep -oE '[a-z]+\.(com|ai)' ~/m4t/$t/task/environment/docker-compose.yaml 2>/dev/null | sort -u | tr '\n' ' ')"; done
grep -n 'cp -rL\|AG=\|read ' ~/m4t/queue/run_queue.sh | cut -c1-200
D=~/m4t/cl_opus55h; P=$(pgrep -f "harbor(.real)? run -p $D/task" | head -1); echo "opus55h harbor pid=$P"
