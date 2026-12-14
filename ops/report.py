"""report.py <out.html> [note.html] : per-arm summary from data/<arm>/steps.tsv and data/host/load.tsv.
Writes the HTML body of the 30-minute report and data/summary.tsv (one row per arm)."""
import csv, glob, os, sys, statistics as st, datetime as dt

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = {"cx63u": "Codex gpt-6.3 ultra, helper on", "cx62u": "Codex gpt-6.2 ultra, helper on",
        "cx63h": "Codex gpt-6.3 high, helper on",
        "cx63nu": "Codex gpt-6.3 ultra, no helper", "cx63nx": "Codex gpt-6.3 xhigh, no helper",
        "cx63nh": "Codex gpt-6.3 high, no helper", "cx62nu": "Codex gpt-6.2 ultra, no helper",
        "cx62nx": "Codex gpt-6.2 xhigh, no helper", "cx62nh": "Codex gpt-6.2 high, no helper",
        "cl_opus55m": "Claude Opus 5.5 max", "cl_opus55h": "Claude Opus 5.5 high",
        "cl_fable": "Claude Fable 5.2 max", "cl_fableh": "Claude Fable 5.2 high",
        "cl_canary": "Claude Opus 5.5 max, 2-step canary", "cl_canaryf": "Claude Fable 5.2 max, 2-step canary",
        "cl_opus55m_nl": "Claude Opus 5.5 max, no time limit", "cl_fable_nl": "Claude Fable 5.2 max, no time limit",
        "cx63nu_nl": "Codex gpt-6.3 ultra, no helper, no time limit", "cx62nu_nl": "Codex gpt-6.2 ultra, no helper, no time limit",
        "cl_opus55_adv": "Claude Opus 5.5 max + Fable 5.2 advisor, no time limit", "cl_opus55_sub": "Claude Opus 5.5 max + Sonnet 5.5 helper, no time limit",
        "cl_fable_sub": "Claude Fable 5.2 max + Sonnet 5.5 helper, no time limit",
        "cx63u_nl": "Codex gpt-6.3 ultra, helper allowed, no time limit", "cx62u_nl": "Codex gpt-6.2 ultra, helper allowed, no time limit",
        }
GEM = {"gem_neonhigh_raw": "Gemini 4 Neon high, no time limit", "gem_neonxh_raw": "Gemini 4 Neon extra high, no time limit",
       "gem_best_raw": "Gemini 4 Carbon high, no time limit"}
if os.path.exists(os.path.join(repo, "data", "gem_carbonxh_raw")):
    GEM["gem_carbonxh_raw"] = "Gemini 4 Carbon extra high, no time limit"


def arm_rows(a):
    p = os.path.join(repo, "data", a, "steps.tsv")
    if not os.path.exists(p):
        return None
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


summ, lines = [], []
for a, label in ARMS.items():
    rows = arm_rows(a)
    if rows is None:
        lines.append(f"<li><b>{label}</b>: not started.</li>")
        continue
    graded = [r for r in rows if r["reward"] != "pending"]
    streak = 0
    for r in graded:
        if num(r["reward"]) == 1.0:
            streak += 1
        else:
            break
    miss = next((r["step"] for r in graded if num(r["reward"]) != 1.0), "")
    walls = [num(r["step_wall_s"]) for r in graded if r["step_wall_s"]]
    tin = sum(num(r.get("in_tok")) + num(r.get("helper_in_tok")) for r in graded)
    tcached = sum(num(r.get("cached_tok")) for r in graded)
    tout = sum(num(r.get("out_tok")) + num(r.get("helper_out_tok")) for r in graded)
    treas = sum(num(r.get("reasoning_tok")) for r in graded)
    live = rows[-1]["step"] if rows and rows[-1]["reward"] == "pending" else "-"
    med = st.median(walls) if walls else 0
    mrow = next((r for r in graded if num(r["reward"]) != 1.0), None)
    last_exc = (rows[-1].get("exception") or "") if rows else ""
    if mrow is not None:
        exc = (mrow.get("exception") or "").strip()
        why = ("out of time" if "AgentTimeoutError" in exc else
               (f"agent error {exc}: check for a quota or machine stop before counting it as a model miss" if exc else "wrong answer"))
        state = f"first miss at {miss} ({why})"
    elif live != "-" and "RuntimeError" in last_exc:
        state = f"cut at {live} by the box (Docker ran out of networks), so {streak} is a lower bound"
    else:
        state = f"working on {live}" if live != "-" else "finished"
    summ.append([a, label, len(graded), streak, miss, live, round(med, 1), int(tin), int(tcached), int(tout), int(treas), state.split(',')[0]])
    lines.append(f"<li><b>{label}</b>: {streak} of 525 passed in a row, {state}. Median step {med:.0f} s. "
                 f"Tokens so far: {tin/1e6:.2f} M in, main thread plus its helper ({tcached/1e6:.2f} M of the main thread input was cached), {tout/1e3:.0f} k out, "
                 f"{treas/1e3:.1f} k reasoning (main thread; helper reasoning not reported by Codex).</li>")

for a, label in GEM.items():
    rows = arm_rows(a)
    if not rows:
        lines.append(f"<li><b>{label}</b>: not started.</li>")
        continue
    streak = 0
    for r in rows:
        if num(r.get("reward")) == 1.0:
            streak += 1
        else:
            break
    # INFRA rows are machine stops, never misses; the arm counts as stopped only if its LAST row is INFRA (a resumed step adds a graded row)
    infra = rows[-1]["step"] if str(rows[-1].get("reward", "")).strip().upper() == "INFRA" else ""
    rows = [r for r in rows if str(r.get("reward", "")).strip().upper() != "INFRA"]
    if not rows:
        lines.append(f"<li><b>{label}</b>: stopped by the machine at {infra} before any graded step.</li>")
        continue
    streak = 0
    for r in rows:
        if num(r.get("reward")) == 1.0:
            streak += 1
        else:
            break
    npass = sum(1 for r in rows if num(r.get("reward")) == 1.0)
    walls = [num(r.get("wall_s")) for r in rows if r.get("wall_s")]
    med = st.median(walls) if walls else 0
    miss = next((r["step"] for r in rows if num(r.get("reward")) != 1.0), "")
    state = f"first miss at {miss}" if miss else f"last graded {rows[-1]['step']}"
    if infra:
        state += f"; stopped by the machine at {infra} (network errors on six tries, not graded), so the count is a lower bound"
    tk = os.path.join(repo, "data", a, "tokens.tsv")
    gtok = None
    if os.path.exists(tk):
        import csv
        with open(tk, encoding="utf-8") as fh:
            trs = list(csv.DictReader(fh, delimiter="\t"))
        if trs:
            keys = [k for k in ("input", "cache_read", "output", "thinking") if k in trs[0]]
            gtok = {k: sum(num(r.get(k)) for r in trs) for k in keys}
    summ.append([a, label, len(rows), streak, miss, "-", round(med, 1)] + ([int(gtok.get("input", 0) + gtok.get("cache_read", 0)), int(gtok.get("cache_read", 0)), int(gtok.get("output", 0) + gtok.get("thinking", 0)), int(gtok.get("thinking", 0))] if gtok else ["", "", "", ""]) + [state.split(";")[0]])
    lines.append(f"<li><b>{label}</b>: {streak} of 525 passed in a row, {state}; {npass} of {len(rows)} graded steps passed "
                 f"(this driver goes on after a miss). Median step {med:.0f} s. Tokens: "
                 + (", ".join(f"{v/1e6:.2f} M {dict(input='in', cache_read='read from cache', output='out', thinking='thinking').get(k, k)}" for k, v in gtok.items()) + " (every try, failed tries included)" if gtok else "not yet pulled for Gemini") + ".</li>")

with open(os.path.join(repo, "data", "summary.tsv"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write("arm\tlabel\tgraded\tconsecutive_passed\tfirst_miss\tlive_step\tmedian_step_s\tin_tok\tcached_tok\tout_tok\treasoning_tok\tstate\n")
    for r in summ:
        fh.write("\t".join(str(x) for x in r) + "\n")

load = os.path.join(repo, "data", "host", "load.tsv")
lt = ""
if os.path.exists(load):
    L = list(csv.reader(open(load, encoding="utf-8"), delimiter="\t"))[1:]
    if L:
        last = L[-1]
        # load.tsv rows: utc, "load1 load5 load15" (one tab field), mem_avail, docker_nets, env_main_containers
        lt = (f"<p>Box at {last[0][11:16]}Z: load {last[1].split()[0]}, {last[2]} memory free, {last[3]} Docker networks in use "
              f"(the test arms and certification share the box).</p>")

# Pace from reward_utc over the last 25 passed steps, and hours to step 525 at that pace (15:05 mistake: a run-out
# forecast was made from a remembered rate; the pace is now printed from the data every report).
pace = []
for a in sorted(os.listdir(os.path.join(repo, "data"))):
    if not a.endswith("_nl"):
        continue
    R = [r for r in arm_rows(a) if r.get("reward") in ("1", "1.0") and r.get("reward_utc")]
    if len(R) < 26:
        continue
    ts = [dt.datetime.strptime(r["reward_utc"][:19], "%Y-%m-%dT%H:%M:%S") for r in R[-26:]]
    h = (ts[-1] - ts[0]).total_seconds() / 3600
    if h > 0:
        rate = 25 / h
        pace.append(f"{a} {len(R)} steps, {rate:.1f} an hour, about {(525 - len(R)) / rate:.1f} h to 525")
lt += ("<p>Pace over the last 25 steps: " + "; ".join(pace) + ".</p>") if pace else ""

note = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else ""
now = dt.datetime.now().strftime("%H:%M")
html = (f"<p>Model test on AWS, {now} IL. Hunt op126, hard tier: 525 steps, a time limit per step of 24 to 480 s, no internet.</p>"
        f"<ul>{''.join(lines)}</ul>{lt}{note}<p>claude-c833554b</p>")
open(sys.argv[1], "w", encoding="utf-8").write(html)
print(html)
