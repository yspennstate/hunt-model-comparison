set -u
R=~/m4t
pin() { for h in "$@"; do ip=$(getent ahostsv4 $h | awk 'NR==1{print $1}'); echo "      - \"$h:$ip\""; done; }
for spec in "cx63u:chatgpt.com auth.openai.com" "cx62x:chatgpt.com auth.openai.com" "cl:api.anthropic.com"; do
  a=${spec%%:*}; hosts=${spec#*:}
  for d in $R/$a/task $R/${a}_canary/task; do
    { echo "services:"; echo "  main:"; echo "    cap_drop:"; echo "      - NET_RAW";
      echo "  harbor-docker-egress-control-sidecar:"; echo "    extra_hosts:"; pin $hosts; } > $d/environment/docker-compose.yaml
    if ! grep -q managed-settings $d/environment/Dockerfile; then
      sed -i 's#^USER 1000:1000$#USER root\nRUN mkdir -p /etc/claude-code \&\& printf %s '"'"'{"permissions":{"deny":["WebSearch","WebFetch"]}}'"'"' > /etc/claude-code/managed-settings.json\nUSER 1000:1000#' $d/environment/Dockerfile
    fi
    python3 ~/.local/share/nonet/nonet_check.py $d > /tmp/nn.$$ 2>&1; echo "$d nonet_rc=$? $(tail -1 /tmp/nn.$$ | cut -c1-160)"
  done
done
cat $R/cl/task/environment/docker-compose.yaml; tail -6 $R/cl/task/environment/Dockerfile | cut -c1-200
