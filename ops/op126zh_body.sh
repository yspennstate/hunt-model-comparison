T=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard
grep -vE "^\s*$" $T/environment/Dockerfile | cut -c1-160 | head -14
docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}' | grep -iE "op126|hb__" | head -5
grep -oE 'FRONT *= *"[^"]*"' $T/task.toml | sort | uniq -c | head -30 | awk '{print $1, $NF}' | tr '\n' ' '; echo
ls $T/steps | wc -l; ls $T/steps/$(ls $T/steps | head -1)
