cd ~/zh && cat > zh3.py <<'PYEOF'
#!/usr/bin/env python3
"""Zero-history check for a chained Harbor hunt, no AI model (c833554b, 14 Dec 2026; design with claude-f8abf3dc).

For each step k of a front, inside one container with --network none:
  real  : state after the reference solves of steps 1..k-1, run solve k, grade k.
  empty : same state, but every earlier artifact truncated to empty before solve k;
          the earlier artifacts are put back before grading (the grader sees the real history).
  off   : same state, but one digit of the newest earlier answer file changed before solve k; put back before grading.
Per step it records two things: whether the answer changes when history is emptied or perturbed (does the step
depend on history?), and whether the grader rejects that answer (does the grader enforce it?).
Prints verdicts only: step, real reward, changed_empty, reward_empty, changed_off, reward_off. Never an answer.

usage: zh.py <task_dir> --image IMG [--fronts f01,f02] [--max-steps N] [--out results.tsv]
"""
import argparse, json, os, re, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("task")
ap.add_argument("--image", required=True)
ap.add_argument("--fronts", default="")
ap.add_argument("--max-steps", type=int, default=0)
ap.add_argument("--out", default="zh_results.tsv")
ap.add_argument("--min-free-gb", type=float, default=8.0)
ap.add_argument("--stop-file", default="")
ap.add_argument("--modes", default="same,empty,off")  # offw: a digit changed in every file the previous step wrote
a = ap.parse_args()
task = os.path.abspath(a.task)
try:
    import tomllib
    cfg = tomllib.load(open(os.path.join(task, "task.toml"), "rb"))
except ImportError:  # the box's python3 is older than 3.11: read the toml inside the (python 3.12) image, network cut
    cfg = json.loads(subprocess.run(
        ["docker", "run", "--rm", "--network", "none", "-v", task + ":/t:ro", a.image, "python3", "-c",
         "import tomllib,json;print(json.dumps(tomllib.load(open('/t/task.toml','rb'))))"],
        capture_output=True, text=True, check=True).stdout)
steps = cfg["steps"]


def env_of(s):
    return (s.get("verifier") or {}).get("env") or {}


def front_of(s):
    return env_of(s).get("FRONT", "_")


fronts = []
for s in steps:
    f = front_of(s)
    if f not in fronts:
        fronts.append(f)
if a.fronts:
    fronts = [f for f in fronts if f in a.fronts.split(",")]

# The hunt image lays out /app at build time (RUN mkdir -p /app/..., COPY env inputs into /app). Replay only those
# lines in the base image, so first steps of a module find their inputs. Package installs are not replayed.
PREP = []
_df = os.path.join(task, "environment", "Dockerfile")
if os.path.exists(_df):
    _lines, _cur = [], ""
    for ln in open(_df, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if ln.endswith("\\"):
            _cur += ln[:-1] + " "
            continue
        _lines.append(_cur + ln)
        _cur = ""
    for ln in _lines:
        if re.match(r"RUN\s+mkdir\s+-p\s+/app", ln) and "&&" not in ln and ";" not in ln:
            PREP.append(ln[3:].strip())
        m = re.match(r"COPY\s+(\S+)\s+(/app/\S+)\s*$", ln)
        if m:
            PREP.append("mkdir -p \"$(dirname %s)\" && cp -a /hunt/environment/%s %s" % (m.group(2), m.group(1), m.group(2)))

HELPER = r'''
import hashlib, os, re, sys
mode, *paths = sys.argv[1:]
if mode == "hash":
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.encode())
        h.update(open(p, "rb").read() if os.path.isfile(p) else b"<missing>")
    print(h.hexdigest()[:16])
elif mode == "empty":
    for p in paths:
        if os.path.isfile(p):
            open(p, "w").close()
elif mode == "off":
    p = paths[0]
    t = open(p, encoding="utf-8", errors="replace").read()
    m = re.search(r"\d", t)
    if m:
        d = str((int(m.group()) + 1) % 10)
        t = t[:m.start()] + d + t[m.end():]
        open(p, "w", encoding="utf-8").write(t)
        print("ok")
    else:
        print("nodigit")
elif mode == "written":
    # files under snapshot B (state after the previous step) that are new or differ from snapshot A (state before it)
    A, B = paths
    for root, _, files in os.walk(B):
        for fn in files:
            fb = os.path.join(root, fn)
            rel = os.path.relpath(fb, B)
            fa = os.path.join(A, rel)
            if not os.path.isfile(fa) or open(fa, "rb").read() != open(fb, "rb").read():
                print("/app/" + rel)
elif mode == "offall":
    n = 0
    for p in paths:
        try:
            t = open(p, encoding="utf-8").read()
        except Exception:
            continue
        m = re.search(r"\d", t)
        if m:
            t = t[:m.start()] + str((int(m.group()) + 1) % 10) + t[m.end():]
            open(p, "w", encoding="utf-8").write(t)
            n += 1
    print(n)
elif mode == "offdig":
    # every digit of every file is changed (d -> d+1 mod 10), so no value read from these files survives
    n = 0
    for p in paths:
        try:
            t = open(p, encoding="utf-8").read()
        except Exception:
            continue
        u = re.sub(r"\d", lambda m: str((int(m.group()) + 1) % 10), t)
        if u != t:
            open(p, "w", encoding="utf-8").write(u)
            n += 1
    print(n)
'''


def sh(cid, cmd, envd=None, timeout=7200):
    args = ["docker", "exec"]
    for k, v in (envd or {}).items():
        args += ["-e", f"{k}={v}"]
    args += [cid, "bash", "-lc", cmd]
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except subprocess.TimeoutExpired:
        return 124, ""


def q(p):
    return "'" + p.replace("'", "'\\''") + "'"


def solve(cid, name, envd):
    sh(cid, "rm -rf /solution && cp -a /hunt/steps/%s/solution /solution" % q(name))
    rc, _ = sh(cid, "cd /solution && bash solve.sh >/dev/null 2>&1", envd)
    return rc


def present(cid, paths):
    rc, _ = sh(cid, " && ".join("[ -s %s ]" % q(p) for p in paths) or "true")
    return "ok" if rc == 0 else "missing"


def grade(cid, name, envd):
    sh(cid, "rm -rf /tests /logs/verifier && mkdir -p /logs/verifier /tests && { [ -d /hunt/tests ] && cp -a /hunt/tests/. /tests/ || true; } && "
            "if [ -d /hunt/steps/%s/tests ]; then cp -a /hunt/steps/%s/tests/. /tests/; fi" % (q(name), q(name)))
    sh(cid, "bash /tests/test.sh >/dev/null 2>&1", envd)
    rc, out = sh(cid, "cat /logs/verifier/reward.txt 2>/dev/null || python3 -c \"import json;print(json.load(open('/logs/verifier/reward.json')).get('reward',''))\" 2>/dev/null")
    return out.splitlines()[-1] if out else "none"


def restore(cid, k):
    sh(cid, "rm -rf /app && cp -a /snap/%d /app" % k)


outf = open(a.out, "a")
MODES = tuple(a.modes.split(","))
HDR = "front\tstep\treward_real\t" + "\t".join("%s_%s" % (c, m) for m in MODES for c in ("changed", "rc", "reward")) + "\tsecs"
print(HDR, flush=True)
if os.path.getsize(a.out) == 0 if os.path.exists(a.out) else True:
    open(a.out, "a").write(HDR + "\n")
for f in fronts:
    fsteps = [s for s in steps if front_of(s) == f]
    if a.max_steps:
        fsteps = fsteps[:a.max_steps]
    cid = subprocess.run(["docker", "run", "-d", "--rm", "--network", "none", "-u", "root",
                          "-v", task + ":/hunt:ro", a.image, "sleep", "infinity"],
                         capture_output=True, text=True).stdout.strip()
    if not cid:
        print(f"{f}\tCONTAINER_FAILED", flush=True)
        continue
    try:
        sh(cid, "mkdir -p /snap /zh && cat > /zh/h.py", None)
        subprocess.run(["docker", "exec", "-i", cid, "bash", "-c", "cat > /zh/h.py"], input=HELPER, text=True)
        for c in PREP:
            rc, _ = sh(cid, c)
            if rc != 0:
                print(f"{f}\tPREP_FAILED\t{c[:60]}", flush=True)
        sh(cid, "mkdir -p /app && cp -a /app /snap/0")
        prev_art = []
        for i, s in enumerate(fsteps, 1):
            t0 = time.time()
            name, envd = s["name"], env_of(s)
            art = list(s.get("artifacts") or [])
            new_art = [p for p in art if p not in prev_art] or art
            hist = [p for p in prev_art]
            # real
            if a.stop_file and os.path.exists(a.stop_file):
                print("STOP file", flush=True); sys.exit(0)
            st = os.statvfs(os.path.expanduser("~"))
            if st.f_bavail * st.f_frsize / 1e9 < a.min_free_gb:
                print("DISK_FLOOR", flush=True); sys.exit(3)
            restore(cid, i - 1)
            src = solve(cid, name, envd)
            _, hr = sh(cid, "python3 /zh/h.py hash " + " ".join(q(p) for p in new_art))
            sh(cid, "rm -rf /snap/%d && cp -a /app /snap/%d && rm -rf /snap/%d" % (i, i, i - 3) if i >= 3 else "rm -rf /snap/%d && cp -a /app /snap/%d" % (i, i))
            rr = grade(cid, name, envd)
            # determinism control: the same real solve again must give the same answer, or every variant looks dependent
            restore(cid, i - 1)
            solve(cid, name, envd)
            _, hr2 = sh(cid, "python3 /zh/h.py hash " + " ".join(q(p) for p in new_art))
            row = [f, name, (rr if hr == hr2 else rr + ":NONDET") + ("" if src == 0 else ":rc%d" % src)]
            # files every step rewrites (a ledger): in both lists. After a variant they come from the REAL run of step k,
            # so the grader sees real history plus the variant's own new answer, nothing else changed.
            shared = [p for p in art if p in prev_art]
            wrote = []
            if i >= 2:
                _, wl = sh(cid, "python3 /zh/h.py written /snap/%d /snap/%d" % (i - 2, i - 1))
                wrote = [p for p in wl.splitlines() if p.strip()]
            for mode in MODES:
                if mode in ("offw", "offwk", "emptyw", "offdigw"):
                    if not wrote:
                        row += ["no_history", "-", "-"]
                        continue
                elif not hist:
                    row += ["no_history", "-", "-"]
                    continue
                restore(cid, i - 1)
                sh(cid, "rm -rf /zh/keep && mkdir -p /zh/keep && for p in %s; do [ -f \"$p\" ] && mkdir -p /zh/keep$(dirname \"$p\") && cp -a \"$p\" /zh/keep\"$p\"; done"
                   % " ".join(q(p) for p in (wrote if mode in ("offw", "offwk", "emptyw", "offdigw") else hist)))
                nw = ""
                if mode == "same":
                    pass  # positive control: the same path with history untouched must give NO / 1.0
                elif mode == "empty":
                    sh(cid, "python3 /zh/h.py empty " + " ".join(q(p) for p in hist))
                elif mode == "offdigw":  # every digit of every file the previous step wrote is changed
                    _, npert = sh(cid, "python3 /zh/h.py offdig " + " ".join(q(p) for p in wrote))
                    nw = "/w%d/alld%s" % (len(wrote), npert)
                elif mode == "emptyw":  # every file the previous step wrote is emptied
                    sh(cid, "python3 /zh/h.py empty " + " ".join(q(p) for p in wrote))
                    nw = "/w%d/emptied" % len(wrote)
                elif mode in ("offw", "offwk"):
                    _, npert = sh(cid, "python3 /zh/h.py offall " + " ".join(q(p) for p in wrote))
                    nw = "/w%d/p%s" % (len(wrote), npert)
                else:
                    ans = [p for p in hist if re.search(r"answer\d*\.json$", p)]
                    tgt = sorted(ans, key=lambda p: int(re.search(r"(\d+)\.json$", p).group(1)) if re.search(r"(\d+)\.json$", p) else -1)[-1:] or hist[-1:]
                    sh(cid, "python3 /zh/h.py off " + q(tgt[0]))
                vrc = solve(cid, name, envd)
                vpres = present(cid, new_art)
                _, hv = sh(cid, "python3 /zh/h.py hash " + " ".join(q(p) for p in new_art))
                if mode != "offwk":  # offwk: the changed history stays on disk at grading (does the grader follow it?)
                    sh(cid, "cp -a /zh/keep/. / 2>/dev/null")
                for p in shared:
                    src = "/snap/%d%s" % (i, p[4:] if p.startswith("/app/") else p)  # /snap/k mirrors /app
                    sh(cid, "[ -f %s ] && cp -a %s %s" % (q(src), q(src), q(p)))
                rv = grade(cid, name, envd)
                row += [("yes" if hv != hr else "NO") if vpres == "ok" else "missing", str(vrc) + nw, rv]
            row.append(str(int(time.time() - t0)))
            line = "\t".join(row)
            print(line, flush=True)
            outf.write(line + "\n")
            outf.flush()
            prev_art = art
    finally:
        subprocess.run(["docker", "rm", "-f", cid], capture_output=True)

PYEOF
nohup nice -n 10 python3 zh3.py ~/zh/chainF/c629-chainF-289 --image python:3.12-slim-bookworm --fronts f01,f02,f03,f04,f05,f08,f09 --modes offdigw --out ~/zh/chainF_offdig.tsv --stop-file ~/zh/STOP --min-free-gb 8 > chainF_offdig.log 2>&1 & echo $! > chainF_offdig.pid
echo "emptyw rows $(tail -n +2 chainF_emptyw.tsv | wc -l)"; awk -F'\t' 'NR>1 && $2~/block-002/{print " ",substr($2,1,4),$4,$5,$6}' chainF_emptyw.tsv
sleep 60; head -3 chainF_offdig.tsv | cut -f2-6 | cut -c1-120
