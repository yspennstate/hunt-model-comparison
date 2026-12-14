for r in $(ls ~/m4t/*/out/*/task__*/result.json ~/m4t/*/out/*/*/result.json 2>/dev/null | sort -u); do n=$(grep -c "Docker compose command failed\|network\b.*exhaust\|could not find an available" $r); [ "$n" -gt 0 ] && echo "$n $r"; done
D=~/m4t/cl_opus55m_nl; touch $D/EXCLUDED_INFRA; echo "verifier compose failed at s0002 08:45Z, box at 31/31 docker networks; not a model result" > $D/EXCLUDED_INFRA
mv $D ~/m4t/cl_opus55m_nl_infra1 && mkdir -p $D && cp -rL ~/m4t/cl_nolimit_task $D/task && echo claude-opus-5-5 > $D/MODEL && grep -c '^timeout_sec = 86400.0' $D/task/task.toml
Q=~/m4t/queue; grep -q '^cl_opus55m_nl ' $Q/QUEUE && echo inqueue || { { echo "cl_opus55m_nl claude claude-opus-5-5 max - -"; cat $Q/QUEUE; } > $Q/QUEUE.new && mv $Q/QUEUE.new $Q/QUEUE; }
grep -n "DONE\|launched\|STARTED" $Q/run_queue.sh | head -8 | cut -c1-160
echo 27 > $Q/NETMAX; echo "nets=$(docker network ls -q | wc -l)"
