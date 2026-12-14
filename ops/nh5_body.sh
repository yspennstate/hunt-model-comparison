P=827368; ps -o args= -p $P | grep -q "harbor.real run -p /home/hunt/m4t/cx63n_canary2/task" && { kill -INT $P; echo "sent INT to $P"; }
echo "excluded: hide_spawn_agent + agents.max_threads=1 did not stop the helper (2 rollouts/step, SubAgentActivity on s0001-s0003)" > ~/m4t/cx63n_canary2/EXCLUDED
mkdir -p ~/m4t/cx63n_canary3; [ -d ~/m4t/cx63n_canary3/task ] || cp -rL ~/m4t/cx63u_canary/task ~/m4t/cx63n_canary3/task
ls ~/m4t/cx63n_canary3/task/steps
sed -i 's/cx63n_canary2/cx63n_canary3/g' ~/m4t/queue/QUEUE; head -3 ~/m4t/queue/QUEUE
grep -n 'MAV2=\|pgrep' ~/m4t_launch.sh | cut -c1-150
sleep 45; ps -o pid= -p $P >/dev/null && echo still_alive || echo canary2_stopped
docker ps --format '{{.Names}}' | grep -ic qaix3ps
rm -f ~/m4t/queue/STOP; setsid nohup ~/m4t/queue/run_queue.sh >/dev/null 2>&1 < /dev/null & sleep 5; tail -3 ~/m4t/queue/queue.log | cut -c1-160
