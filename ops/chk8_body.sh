echo "nets $(docker network ls -q | wc -l)"
cd ~/zh/op126_tree/steps; n=0; bad=0; for i in $(seq 26 25 501); do s=$(printf s%04d $i); m=$(( (i-1)/25 )); pm=$(printf m%d $m); n=$((n+1)); grep -q "op126-$pm/" $s/instruction.md && { bad=$((bad+1)); echo "  $s names op126-$pm"; }; done; echo "module starts checked $n, naming previous module $bad"
