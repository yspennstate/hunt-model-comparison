set -u
H=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard
C=~/certq024/work/1_hx_cold-opchain-op126-v2-small/opchain-op126-v2-small/environment/Dockerfile
R=~/m4t
mkdir -p $R
cat > $R/mk_arm.py <<'PYEOF'
import sys, re, os, shutil, hashlib, json
src, dst, hosts, nsteps = sys.argv[1], sys.argv[2], sys.argv[3].split(','), int(sys.argv[4])
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src, dst, symlinks=True)
t = open(f'{dst}/task.toml', encoding='utf-8').read()
allow = 'network_mode = "allowlist"\nallowed_hosts = [' + ', '.join(f'"{h}"' for h in hosts) + ']'
n_before = t.count('network_mode = "no-network"')
t = t.replace('network_mode = "no-network"', allow)
if nsteps:  # canary: keep header + first nsteps step blocks
    parts = t.split('\n[[steps]]\n')
    t = parts[0] + ''.join('\n[[steps]]\n' + p for p in parts[1:1+nsteps])
    keep = {f's{i:04d}' for i in range(1, nsteps+1)}
    for s in os.listdir(f'{dst}/steps'):
        if s not in keep: shutil.rmtree(f'{dst}/steps/{s}')
open(f'{dst}/task.toml', 'w', encoding='utf-8').write(t)
h = hashlib.sha256()
for root, _, files in sorted(os.walk(f'{dst}/steps')):
    for f in sorted(files):
        p = os.path.join(root, f); h.update(p[len(dst):].encode()); h.update(open(p, 'rb').read())
print(json.dumps({'dst': dst, 'replaced_no_network': n_before, 'steps_blocks': t.count('[[steps]]'),
                  'step_dirs': len(os.listdir(f'{dst}/steps')), 'steps_sha256': h.hexdigest()}))
PYEOF
mkimg() {  # $1 = arm dir
  cp $C $1/task/environment/Dockerfile
  sed -i 's#@openai/codex@0.170.0#@openai/codex@0.177.3 @anthropic-ai/claude-code@2.1.346#' $1/task/environment/Dockerfile
  grep -o 'npm install -g [^&]*' $1/task/environment/Dockerfile
}
for spec in "cx63u:chatgpt.com,auth.openai.com" "cx62x:chatgpt.com,auth.openai.com" "cl:api.anthropic.com"; do
  a=${spec%%:*}; hosts=${spec#*:}
  mkdir -p $R/$a $R/${a}_canary
  python3 $R/mk_arm.py $H $R/$a/task $hosts 0
  python3 $R/mk_arm.py $H $R/${a}_canary/task $hosts 2
  mkimg $R/$a; mkimg $R/${a}_canary
  python3 ~/.local/share/nonet/nonet_check.py $R/$a/task 2>&1 | tail -2
  python3 ~/.local/share/nonet/nonet_check.py $R/${a}_canary/task 2>&1 | tail -1
done
(cd $H && find steps -type f | sort | xargs sha256sum | sha256sum)
du -sh $R; df -h / | tail -1
