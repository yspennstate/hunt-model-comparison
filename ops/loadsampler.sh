mkdir -p ~/m4t/host
cat > ~/m4t/host/sample.sh <<'EOF'
#!/bin/bash
# host load every 30 s while any m4t arm is live; stops when ~/m4t/host/STOP exists
while [ ! -f ~/m4t/host/STOP ]; do
  L=$(cut -d' ' -f1-3 /proc/loadavg)
  M=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  N=$(docker network ls -q | wc -l)
  E=$(docker ps --format '{{.Names}}' | grep -c 'env-main')
  echo -e "$(date -u +%FT%TZ)\t$L\t${M}MB\t$N\t$E" >> ~/m4t/host/load.tsv
  sleep 30
done
EOF
chmod +x ~/m4t/host/sample.sh
if pgrep -f 'm4t/host/sample.sh' >/dev/null; then echo already_running; else
  [ -f ~/m4t/host/load.tsv ] || echo -e "utc\tload1\tload5\tload15\tmem_avail\tdocker_nets\tenv_main_containers" > ~/m4t/host/load.tsv
  setsid nohup ~/m4t/host/sample.sh >/dev/null 2>&1 < /dev/null & sleep 2; echo started; fi
sleep 32; tail -2 ~/m4t/host/load.tsv
python3 ~/m4t/rows.py ~/m4t/cx63u
