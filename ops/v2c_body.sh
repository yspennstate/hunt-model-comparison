cd ~/zh; ps -p 3923189 -o pid,etime | tail -1; cut -f2- v2_canary.tsv | cut -c1-200; tail -3 v2_canary.log | cut -c1-200
