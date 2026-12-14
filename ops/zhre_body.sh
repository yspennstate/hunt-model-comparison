cd ~/zh; touch STOP
for i in $(seq 1 30); do kill -0 $(cat full.pid) 2>/dev/null || break; sleep 4; done
kill -0 $(cat full.pid) 2>/dev/null && { echo STILL_RUNNING; exit 0; }
mv chainF_full.tsv chainF_full_noprep.tsv; mv zh2.py zh.py; rm -f STOP full.pid
nohup nice -n 10 python3 zh.py ~/zh/chainF/c629-chainF-289 --image python:3.12-slim-bookworm --out chainF_full.tsv --stop-file ~/zh/STOP --min-free-gb 8 > chainF_full.log 2>&1 &
echo $! > full.pid; sleep 20; echo launched pid=$(cat full.pid) alive=$(kill -0 $(cat full.pid) && echo yes); head -3 chainF_full.log | cut -c1-120
