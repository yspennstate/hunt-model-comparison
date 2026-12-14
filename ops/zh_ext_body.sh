cd ~/zh
[ -f STOP ] && echo "STOP present" 
df -BG --output=avail ~ | tail -1
nohup nice -n 10 python3 zh3.py ~/zh/chainF/c629-chainF-289 --image python:3.12-slim-bookworm --fronts f10,f11,f12,f22,f23,f24,f25 --modes emptyw,offdigw --out ~/zh/chainF_ext_f10_f25.tsv --stop-file ~/zh/STOP --min-free-gb 8 > chainF_ext.log 2>&1 & echo $! > chainF_ext.pid
sleep 20; echo "pid $(cat chainF_ext.pid) alive=$(kill -0 $(cat chainF_ext.pid) 2>/dev/null && echo yes || echo no)"; tail -3 chainF_ext.log | cut -c1-200
