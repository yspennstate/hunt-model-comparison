cd ~/zh
for h in op168 op163 op167; do d=~/w629/opb/fl/opchain-$h-v2; [ -d $d ] && echo "$h steps $(ls $d/steps | wc -l) tests_top $([ -d $d/tests ] && echo y || echo n) img $(grep -m1 -E '^FROM' $d/environment/Dockerfile 2>/dev/null)" || echo "$h missing"; done
docker images --format '{{.Repository}}:{{.Tag}}' | grep -iE "op16[378]" | head
