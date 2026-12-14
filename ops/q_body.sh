if pgrep -f m4t_launch.sh >/dev/null; then echo "launch in progress: restart deferred"; else kill $(cat ~/m4t/queue/PID); sleep 2; setsid nohup ~/m4t/queue/run_queue.sh >/dev/null 2>&1 < /dev/null & sleep 3; echo "queue restarted pid=$(cat ~/m4t/queue/PID)"; fi
grep -E 'launch|check|hold' ~/m4t/queue/queue.log | tail -4 | cut -c1-150; echo "nets=$(docker network ls -q | wc -l)"
