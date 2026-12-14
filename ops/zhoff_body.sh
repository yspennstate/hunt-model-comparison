cd ~/zh; echo rows=$(($(wc -l < chainF_full.tsv)-1))
awk -F'\t' 'NR>1 && $10=="NO"' chainF_full.tsv | cut -f1-3,10-12
echo "== not reproduced (reward_real not 1.0)"
awk -F'\t' 'NR>1 && $3!="1.0"{print $1, $3}' chainF_full.tsv | sort | uniq -c
for s in $(awk -F'\t' 'NR>1 && $10=="NO"{print $2}' chainF_full.tsv); do
  d=~/zh/chainF/c629-chainF-289/steps/$s
  echo "== $s"; grep -oE "/app/[A-Za-z0-9_./-]*(answer|input)[0-9]*\.json" $d/instruction.md | sort -u | head -6
  grep -nE "^def |json.load|history\[" $d/solution/oracle.py | head -8 | cut -c1-120
done
