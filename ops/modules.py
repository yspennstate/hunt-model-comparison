import os, re, json, sys, collections
d = sys.argv[1]
mods = collections.OrderedDict()
for s in sorted(os.listdir(f"{d}/steps")):
    t = open(f"{d}/steps/{s}/instruction.md", encoding="utf-8").read()
    m = re.search(r"/app/(op126-m\d+)/", t)
    mod = m.group(1) if m else "?"
    js = re.search(r"```json\n(\{.*?\})\n```", t, re.S)
    j = json.loads(js.group(1)) if js else {}
    tl = re.search(r"Time limit is (\d+) s", t)
    body = [l for l in t.splitlines() if l.strip() and not l.startswith(("#", "```", "{"))]
    g = open(f"{d}/steps/{s}/tests/grade.py", encoding="utf-8").read()
    e = mods.setdefault(mod, {"steps": [], "keys": set(), "first": body[0][:110] if body else "", "tl": set(),
                              "chars": [], "nvals": [], "grader_lines": [], "timed_grader": 0})
    e["steps"].append(s); e["keys"].update(k for k in j if k not in ("step", "upstream")); e["chars"].append(len(t))
    if tl: e["tl"].add(int(tl.group(1)))
    if "n" in j and isinstance(j["n"], int): e["nvals"].append(j["n"])
    e["grader_lines"].append(g.count("\n"))
    if re.search(r"time\.(time|perf_counter|monotonic)", g): e["timed_grader"] += 1
for mod, e in mods.items():
    print(f"{mod}\t{e['steps'][0]}-{e['steps'][-1]}\tn={len(e['steps'])}\tkeys={','.join(sorted(e['keys']))[:70]}"
          f"\tN={min(e['nvals']) if e['nvals'] else '-'}..{max(e['nvals']) if e['nvals'] else '-'}"
          f"\tlimit_s={sorted(e['tl']) or '-'}\tchars={min(e['chars'])}..{max(e['chars'])}"
          f"\tgrader_lines={min(e['grader_lines'])}..{max(e['grader_lines'])}\ttimed_grader={e['timed_grader']}"
          f"\tfirst={e['first']}")
