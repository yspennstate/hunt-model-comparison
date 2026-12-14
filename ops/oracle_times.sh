J=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/out_oracle/c24_000_w_00_1_hx_opchain-op126-v2-hard_oracle
cat > /tmp/m4t_ot.py <<'PYEOF'
import os, glob, json, sys, statistics as st
J = sys.argv[1]
T = glob.glob(J + "/task__*") or glob.glob(J + "/*__*")
T = T[0]
r = json.load(open(J + "/result.json"))
print("job started", r.get("started_at"), "finished", r.get("finished_at"))
rows = []
for sd in sorted(glob.glob(T + "/steps/s*")):
    f = [x for x in glob.glob(sd + "/**/*", recursive=True) if os.path.isfile(x)]
    rw = sd + "/verifier/reward.json"
    if not f or not os.path.exists(rw):
        continue
    rows.append((os.path.basename(sd), min(map(os.path.getmtime, f)), os.path.getmtime(rw), json.load(open(rw)).get("reward")))
prev = None
out = []
for s, a, b, rew in rows:
    w = b - prev if prev else None
    prev = b
    out.append((s, w, rew))
print("steps", len(out), "all_pass", all(x[2] == 1.0 for x in out))
for m in range(21):
    seg = [x for x in out[m*25:(m+1)*25] if x[1] is not None]
    if not seg: continue
    ws = [x[1] for x in seg]
    mx = max(seg, key=lambda x: x[1])
    print(f"m{m+1}\tmedian {st.median(ws):.0f}s\tmax {mx[1]:.0f}s at {mx[0]}\tlast {seg[-1][1]:.0f}s")
PYEOF
python3 /tmp/m4t_ot.py $J
