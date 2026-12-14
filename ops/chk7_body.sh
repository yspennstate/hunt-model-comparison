echo "nets $(docker network ls -q | wc -l)"
cd ~/zh/op126_tree/steps; n=0; bad=0; for i in $(seq 26 25 501); do s=$(printf s%04d $i); m=$(( (i-1)/25 )); pm=$(printf m%d $m); n=$((n+1)); grep -q "op126-$pm/" $s/instruction.md && { bad=$((bad+1)); echo "  $s names op126-$pm"; }; done; echo "module starts checked $n, naming previous module $bad"
for h in op168:opchain-op168-v2__69nxsss__env-main op163:opchain-op163-v2__uhfh44f__env-main op167:opchain-op167-v2__9aajwrn__env-main; do docker tag ${h#*:}:latest zh-${h%%:*}:keep && echo "tagged zh-${h%%:*}:keep"; done
awk -F'\t' 'NR>1{print $1,$5,$7,$8}' ~/m4t/gem_best/*/steps.tsv 2>/dev/null | tail -4
ls ~/m4t/gem_best/ | head
