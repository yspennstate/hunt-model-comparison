cd ~/zh
echo "== arms alive: $(for d in ~/m4t/*/; do a=$(basename $d); pgrep -f "m4t/$a/" >/dev/null && echo -n "$a "; done)"
echo "== op126 rows $(tail -n +2 op126_v2.tsv | wc -l); s0024-27:"; awk -F'\t' '$1~/^s002[4-7]$/{print " ",$1,$3,$4,$5,$7,$9}' op126_v2.tsv
echo "== emptyw header: $(head -1 chainF_emptyw.tsv | cut -f1-7)"; echo "rows $(tail -n +2 chainF_emptyw.tsv | wc -l)"; awk -F'\t' 'NR>1 && $2 ~ /block-002/{print " ",$2,$4,$5,$6}' chainF_emptyw.tsv | cut -c1-130; grep -c emptyw zh2.py
