cd ~/zh && cp chainF_full.tsv chainF_snap.tsv && echo "rows $(($(wc -l < chainF_snap.tsv)-1))"
python3 zh_table.py chainF_snap.tsv 2>&1 | tail -3
python3 zhno_check.py ~/zh/chainF/c629-chainF-289 chainF_snap.tsv | awk -F'\t' 'NR>1{print $4}' | sort | uniq -c
echo "== cx62h task path"
for f in $(ls -d ~/m4t/jobs/*cx62h* ~/m4t/*/cx62h* 2>/dev/null | head -3); do grep -rhoE '"path": *"[^"]*"|task[_-]?path[^,]*' $f/config.json 2>/dev/null | head -2; done
grep -rlE 'cx62h' ~/m4t/*.sh 2>/dev/null | head -3 | while read s; do echo "-- $s"; grep -nE 'op126[^ "]*' -o $s | sort -u | head -4; done
echo "== gem pack"
grep -noE 'op126[^ "]*|contestant[^ "]*' ~/m4t/gem/run_gem5.sh 2>/dev/null | sort -u | head -5
