cd ~/zh && T=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard
nohup nice -n 10 python3 zh2.py $T --image gemarm:op126 --modes same,offw --out ~/zh/op126_v2.tsv --stop-file ~/zh/STOP_op126 --min-free-gb 8 > ~/zh/op126_v2.log 2>&1 &
echo $! > ~/zh/op126_v2.pid; echo "op126 zh pid $(cat ~/zh/op126_v2.pid)"; sleep 45; cut -f2- ~/zh/op126_v2.tsv | cut -c1-160; tail -2 ~/zh/op126_v2.log | cut -c1-200; wc -l < ~/zh/v2_full.tsv
