"""rows.py <arm_dir> : write <arm_dir>/steps.tsv from a Harbor job (one row per step reached).
Columns: step, reward, first_file_utc, reward_utc, step_wall_s (reward mtime minus previous step's reward mtime,
first step from job start), in_tok, cached_tok, out_tok, reasoning_tok (summed from the step's agent logs).
Step wall time includes the verifier; agent-only time is not separable from file stamps alone."""
import os, sys, json, glob, datetime as dt

arm = sys.argv[1]
jobs = sorted(glob.glob(f"{arm}/out/*/"))
if not jobs:
    print("NO_JOB"); sys.exit(3)
job = jobs[-1]
trials = glob.glob(f"{job}/task__*")
if not trials:
    print("NO_TRIAL"); sys.exit(3)
T = trials[0]
started = json.load(open(f"{job}/result.json")).get("started_at")
t0 = dt.datetime.fromisoformat(started.replace("Z", "")).replace(tzinfo=dt.timezone.utc).timestamp() if started else None


def toks(d):
    s = [0, 0, 0, 0]
    for f in glob.glob(f"{d}/**/*", recursive=True):
        if not os.path.isfile(f) or os.path.getsize(f) > 50_000_000:
            continue
        try:
            for line in open(f, encoding="utf-8", errors="ignore"):
                if '"usage"' not in line:
                    continue
                try:
                    j = json.loads(line)
                except Exception:
                    continue
                u = j.get("usage") or (j.get("message") or {}).get("usage") or {}
                s[0] += u.get("input_tokens", 0) or 0
                s[1] += (u.get("cached_input_tokens", 0) or 0) + (u.get("cache_read_input_tokens", 0) or 0)
                s[2] += u.get("output_tokens", 0) or 0
                s[3] += u.get("reasoning_output_tokens", 0) or 0
        except OSError:
            pass
    return s


rows, prev = [], t0
for sd in sorted(glob.glob(f"{T}/steps/s*")):
    st = os.path.basename(sd)
    rf = None
    for c in (f"{sd}/verifier/reward.json", f"{sd}/verifier/reward.txt"):
        if os.path.exists(c):
            rf = c
            break
    files = [f for f in glob.glob(f"{sd}/**/*", recursive=True) if os.path.isfile(f)]
    first = min((os.path.getmtime(f) for f in files), default=None)
    if rf:
        txt = open(rf).read().strip()
        try:
            reward = json.loads(txt)["reward"] if txt.startswith("{") else float(txt)
        except Exception:
            reward = txt
        rt = os.path.getmtime(rf)
    else:
        reward, rt = "pending", None
    wall = round(rt - prev, 1) if (rt and prev) else ""
    if rt:
        prev = rt
    iso = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if x else ""
    rows.append([st, reward, iso(first), iso(rt), wall] + toks(f"{sd}/agent"))
hdr = ["step", "reward", "first_file_utc", "reward_utc", "step_wall_s", "in_tok", "cached_tok", "out_tok", "reasoning_tok"]
with open(f"{arm}/steps.tsv", "w") as fh:
    fh.write("\t".join(hdr) + "\n")
    for r in rows:
        fh.write("\t".join(str(x) for x in r) + "\n")
done = [r for r in rows if r[1] != "pending"]
passed = sum(1 for r in done if r[1] == 1.0 or r[1] == 1)
print(f"arm={os.path.basename(arm.rstrip('/'))} steps_reached={len(rows)} graded={len(done)} passed={passed} "
      f"last={rows[-1][0] if rows else '-'} last_reward={rows[-1][1] if rows else '-'}")
