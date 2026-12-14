D=~/zh/chainF/c629-chainF-289/steps
for s in s014 s015 s094; do d=$(ls -d $D/${s}-* | head -1); echo "== $(basename $d)"
  grep -ohE "/app/[A-Za-z0-9_./{}-]+" $d/solution/solve.sh $d/solution/*.py 2>/dev/null | sort | uniq -c | head -8
  grep -oE "/app/[A-Za-z0-9_./-]+" $d/instruction.md | sort -u | head -6
done
echo "== zh.py: which file does 'off' perturb"
grep -nE "def perturb|newest|answer.*json|off" ~/zh/zh.py | head -12 | cut -c1-140
echo "== zh progress"; echo rows=$(($(wc -l < ~/zh/chainF_full.tsv)-1)) bad_real=$(awk -F'\t' 'NR>1 && $3!="1.0"' ~/zh/chainF_full.tsv | wc -l)
echo "== opus55m_nl"; ls -t ~/m4t/cl_opus55m_nl/out 2>/dev/null | head -2; f=$(ls -td ~/m4t/cl_opus55m_nl/out/*/*/ 2>/dev/null | head -1); echo $f; ls -la --time-style=+%H:%M "$f"agent 2>/dev/null | tail -4
date -u +%H:%MZ
