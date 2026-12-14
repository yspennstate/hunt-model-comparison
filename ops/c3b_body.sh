P=827368; ps -o args= -p $P | grep -q "harbor.real run -p /home/hunt/m4t/cx63n_canary2/task" && { kill -TERM $P; echo "TERM $P"; }
rm -f ~/m4t/queue/SKIPPED ~/m4t/cx63n_canary3/SKIPPED
