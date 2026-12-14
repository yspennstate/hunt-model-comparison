cat > /tmp/walk_c833.py <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
def walk(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and 'Docker compose command failed' in v:
                print(sys.argv[2], p + '/' + k, v[:160].replace('\n', ' '))
            else:
                walk(v, p + '/' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, p + '[' + str(i) + ']')
walk(r)
print(sys.argv[2], 'finished_at', r.get('finished_at'))
PY
for a in cl_opus55h cx62u cx63nh cx63nx cl_opus55m_nl_infra1; do J=$(ls -d ~/m4t/$a/out/*/task__* | tail -1)
 python3 /tmp/walk_c833.py $J/result.json $a 2>&1 | cut -c1-260
 echo "$a running=$(pgrep -f "harbor.real run -p /home/hunt/m4t/$a/" | wc -l) last=$(tail -1 ~/m4t/$a/steps.tsv | cut -f1-2,14)"
done
