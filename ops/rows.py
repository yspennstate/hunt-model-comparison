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
    """Codex: sum each rollout's last total_token_usage; the first rollout (by name) is the main thread, the rest
    are helper agents. Returns [in, cached, out, reasoning, helper_in, helper_out, n_rollouts].
    Claude / other agents (no rollouts): fall back to usage lines in the agent logs, helper columns 0."""
    if os.path.exists(f"{d}/claude-code.txt"):
        return toks_claude(f"{d}/claude-code.txt") + [0, 0, 1]
    ro = sorted(glob.glob(f"{d}/sessions/**/*.jsonl", recursive=True))
    if ro:
        s = [0, 0, 0, 0, 0, 0, len(ro)]
        for i, f in enumerate(ro):
            last = None
            for line in open(f, encoding="utf-8", errors="ignore"):
                if '"token_count"' in line:
                    try:
                        last = (json.loads(line).get("payload", {}).get("info") or {}).get("total_token_usage") or last
                    except Exception:
                        pass
            if not last:
                continue
            if i == 0:
                s[0] += last.get("input_tokens", 0); s[1] += last.get("cached_input_tokens", 0)
                s[2] += last.get("output_tokens", 0); s[3] += last.get("reasoning_output_tokens", 0)
            else:
                s[4] += last.get("input_tokens", 0); s[5] += last.get("output_tokens", 0)
        return s
    return toks_logs(d) + [0, 0, 0]


def toks_claude(f):
    """Claude Code stream-json: one usage per API message, repeated on every content block of that message, so keep
    the last usage seen for each message id. in = input + cache writes + cache reads (the whole prompt, as Codex
    counts it), cached = cache reads, out = output (thinking included; Claude does not report it apart)."""
    # The stream's per-message usage is a mid-stream snapshot (output 3-7 tokens), so it is not used. A finished turn
    # writes a "result" event with the turn's totals; a turn cut by the time limit has none, and then each message's
    # largest usage in the session transcript is summed instead.
    def add(s, u):
        cr = u.get("cache_read_input_tokens", 0) or 0
        s[0] += (u.get("input_tokens", 0) or 0) + (u.get("cache_creation_input_tokens", 0) or 0) + cr
        s[1] += cr
        s[2] += u.get("output_tokens", 0) or 0
        s[3] += (u.get("output_tokens_details") or {}).get("thinking_tokens", 0) or 0
    s = [0, 0, 0, 0]
    for line in open(f, encoding="utf-8", errors="ignore"):
        if '"type":"result"' in line:
            try:
                add(s, json.loads(line).get("usage") or {})
            except Exception:
                pass
    if s[0] or s[2]:
        return s
    best = {}
    for sf in glob.glob(os.path.join(os.path.dirname(f), "sessions", "**", "*.jsonl"), recursive=True):
        for line in open(sf, encoding="utf-8", errors="ignore"):
            if '"usage"' not in line:
                continue
            try:
                m = json.loads(line).get("message") or {}
            except Exception:
                continue
            u = m.get("usage")
            if m.get("id") and u and (u.get("output_tokens") or 0) >= (best.get(m["id"], {}).get("output_tokens") or 0):
                best[m["id"]] = u
    for u in best.values():
        add(s, u)
    return s


def toks_logs(d):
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


def step_exceptions(res):
    """step name -> exception type recorded by Harbor for that step ('' when none)."""
    out = {}

    def walk(o, cur=None):
        if isinstance(o, dict):
            cur = o.get("step_name", cur)
            if cur and o.get("exception_type"):
                out[cur] = o["exception_type"]
            for v in o.values():
                walk(v, cur)
        elif isinstance(o, list):
            for v in o:
                walk(v, cur)
    try:
        walk(json.load(open(res)))
    except Exception:
        pass
    return out


def served(d):
    """Models that answered in this step (Claude: message.model of assistant events); '' for Codex."""
    f = f"{d}/claude-code.txt"
    if not os.path.exists(f):
        return ""
    ms = set()
    for line in open(f, encoding="utf-8", errors="ignore"):
        if '"assistant"' in line and '"model"' in line:
            try:
                m = (json.loads(line).get("message") or {}).get("model")
            except Exception:
                m = None
            if m:
                ms.add(m)
    return "+".join(sorted(ms))


EXC = step_exceptions(f"{T}/result.json")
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
    rows.append([st, reward, iso(first), iso(rt), wall] + toks(f"{sd}/agent") + [EXC.get(st, ""), served(f"{sd}/agent")])
hdr = ["step", "reward", "first_file_utc", "reward_utc", "step_wall_s", "in_tok", "cached_tok", "out_tok", "reasoning_tok",
       "helper_in_tok", "helper_out_tok", "n_rollouts", "exception", "served_model"]
with open(f"{arm}/steps.tsv", "w") as fh:
    fh.write("\t".join(hdr) + "\n")
    for r in rows:
        fh.write("\t".join(str(x) for x in r) + "\n")
done = [r for r in rows if r[1] != "pending"]
passed = sum(1 for r in done if r[1] == 1.0 or r[1] == 1)
print(f"arm={os.path.basename(arm.rstrip('/'))} steps_reached={len(rows)} graded={len(done)} passed={passed} "
      f"last={rows[-1][0] if rows else '-'} last_reward={rows[-1][1] if rows else '-'}")
