rm -f ~/m4t/cx63n_canary3/SKIPPED
pgrep -af 'm4t/queue/run_queue.sh' | grep -v pgrep; cat ~/m4t/queue/PID
ps -o pid= -p 827368 >/dev/null && echo canary2_harbor_alive || echo canary2_harbor_gone
docker ps --format '{{.Names}}' | grep -i qaix3ps
sleep 50; tail -3 ~/m4t/queue/queue.log | cut -c1-170; cat ~/m4t/cx63n_canary3/STARTED 2>/dev/null
