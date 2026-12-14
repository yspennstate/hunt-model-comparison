H=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard/steps
N=~/certq024/work/000_w_00_1_hx_opchain-op126-v2/opchain-op126-v2/steps
n=0; d=0; L=""
for s in $(ls $N | head -200); do n=$((n+1))
 c=$(diff <(tr '\n' ' ' < $N/$s/instruction.md | sed 's/\. /.\n/g') <(tr '\n' ' ' < $H/$s/instruction.md | sed 's/\. /.\n/g') | grep -E "^< " | grep -vE "Time limit is" | wc -l)
 if [ "$c" -gt 0 ]; then d=$((d+1)); L="$L $n"; fi
done
echo "steps $n, steps where hard drops a non-time-limit sentence: $d"; echo "which:$L" | cut -c1-900
echo "== job configs naming cx62nh"
grep -rlsE "cx62nh" ~/m4t --include=*.sh --include=*.json --include=*.toml --include=*.yaml 2>/dev/null | head -5
for f in $(grep -rlsE "cx62nh" ~/m4t --include=*.sh 2>/dev/null | head -3); do grep -nE "op126|tgz|task" $f | head -6 | cut -c1-220; done
ls -d ~/m4t/jobs*/*cx62nh* ~/jobs*/*cx62nh* 2>/dev/null | head; 
