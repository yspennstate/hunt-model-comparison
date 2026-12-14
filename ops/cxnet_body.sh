for n in cxnet gemnet; do echo "$n: $(docker network inspect $n --format '{{range .Containers}}{{.Name}} {{end}}' 2>/dev/null | cut -c1-300)"; done
docker ps --format '{{.Names}}' | grep -c egress-control-sidecar
date -u +%H:%MZ
