J=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/out_oracle/c24_000_w_00_1_hx_opchain-op126-v2-hard_oracle
T=$(ls -d $J/*__* | head -1)
cat > /tmp/m4t_split.py <<'PYEOF'
import os, sys, glob, datetime as dt
T = sys.argv[1]
def times(d):
    f = [x for x in glob.glob(d + "/**/*", recursive=True) if os.path.isfile(x)]
    return (min(map(os.path.getmtime, f)), max(map(os.path.getmtime, f))) if f else (None, None)
steps = sorted(glob.glob(T + "/steps/s*"))
prev_end = None
for sd in steps:
    s = os.path.basename(sd)
    a0, a1 = times(sd + "/agent"); v0, v1 = times(sd + "/verifier")
    if s in sys.argv[2:]:
        print(s, "agent_files", round(a1 - a0, 1) if a0 else "-", "| prev_reward->agent_last", round(a1 - prev_end, 1) if (a1 and prev_end) else "-",
              "| agent_last->reward", round(v1 - a1, 1) if (v1 and a1) else "-", "| agent:", sorted(os.listdir(sd + "/agent"))[:4])
    prev_end = v1 or prev_end
PYEOF
python3 /tmp/m4t_split.py $T s0011 s0048 s0084 s0154 s0318 s0444 s0500 s0001 s0002
ls $T/steps/s0048/agent; head -c 600 $T/steps/s0048/agent/oracle.txt 2>/dev/null
grep -n 'timeout' ~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard/task.toml | sed -n '1,6p'
