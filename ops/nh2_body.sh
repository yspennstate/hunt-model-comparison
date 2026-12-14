sed -i 's/cx63n_canary/cx63n_canary2/g' ~/m4t/queue/QUEUE
sed -i 's/sp=\$(cat/hs=$(cat $J\/steps\/$s\/agent\/sessions\/*\/*\/*\/rollout-*.jsonl 2>\/dev\/null | grep -o spawn_agent | wc -l); sp=$(cat/; s/spawn_calls=\$sp"/spawn_calls=$sp spawn_mentions=$hs"/' ~/m4t/queue/check_nohelp.sh
grep -n 'spawn_mentions' ~/m4t/queue/check_nohelp.sh | cut -c1-120; head -2 ~/m4t/queue/QUEUE
grep -n XCFG= ~/m4t_launch.sh
kill -0 $(cat ~/m4t/queue/PID) && echo queue_alive
