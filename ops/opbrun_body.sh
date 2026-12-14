cd ~/zh && cat > opb_seq.sh <<'SH'
cd ~/zh
for pair in op168:opchain-op168-v2__69nxsss__env-main op163:opchain-op163-v2__uhfh44f__env-main op167:opchain-op167-v2__9aajwrn__env-main; do
  h=${pair%%:*}; img=${pair#*:}; [ -f STOP_opb ] && break
  rm -rf ${h}_tree && cp -rL ~/w629/opb/fl/opchain-$h-v2 ${h}_tree && (cd ${h}_tree && find . -type f | sort | xargs sha256sum | sha256sum | cut -c1-16) > ${h}_tree.sha
  nice -n 10 python3 zh2.py ~/zh/${h}_tree --image $img --modes same,offw --out ~/zh/${h}_v2.tsv --stop-file ~/zh/STOP_opb --min-free-gb 8 > ${h}_v2.log 2>&1
done
SH
ls -d ~/w629/opb/fl/opchain-op168-v2/steps >/dev/null && echo op168 ok
nohup bash opb_seq.sh > opb_seq.log 2>&1 & echo $! > opb_seq.pid; sleep 50; head -4 op168_v2.tsv | cut -f2-8 | cut -c1-140; tail -2 op168_v2.log | cut -c1-200
