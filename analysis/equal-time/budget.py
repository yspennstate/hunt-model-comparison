"""Whole-hunt time budget comparison from the 14 Dec op126 data (no rerun).
For each run without a per-step limit: wall clock from the start of step 1; steps passed in a row by hour T."""
import csv, io, json, sys, zipfile, datetime as dt
z = zipfile.ZipFile(sys.argv[1])
summ = {r["arm"]: r for r in csv.DictReader(io.StringIO(z.read("results/summary.tsv").decode()), delimiter="\t")}
steps = list(csv.DictReader(io.StringIO(z.read("results/steps.tsv").decode()), delimiter="\t"))
arms = [a for a, r in summ.items() if r["day"] == "1"]
ts = lambda s: dt.datetime.fromisoformat(s).timestamp()
out = {}
for a in arms:
    rs = sorted((r for r in steps if r["arm"] == a), key=lambda r: int(r["step"]))
    t0 = ts(rs[0]["utc"]) - float(rs[0]["seconds"])          # utc is the end of the step
    curve, run = [], True
    for r in rs:
        if run and float(r["grade"] or 0) >= 1.0 and int(r["step"]) == len(curve) + 1:
            curve.append((ts(r["utc"]) - t0) / 3600)
        else:
            run = False
    end_h = (ts(summ[a]["end"]) - t0) / 3600
    out[a] = {"label": summ[a]["label"], "event": summ[a]["event"], "score": int(summ[a]["score"]),
              "end_h": end_h, "sum_step_h": round(sum(float(r["seconds"] or 0) for r in rs) / 3600, 3),
              "curve_h": curve, "tokens": int(summ[a]["total_tokens"])}
# the equal budget: the earliest end among runs not ended by a wrong answer
cut = {a: v for a, v in out.items() if v["event"] != "grade zero"}
B = min(v["end_h"] for v in cut.values())
Bname = min(cut, key=lambda a: cut[a]["end_h"])
def at(v, T): return sum(1 for h in v["curve_h"] if h <= T)
res = {"budget_h": round(B, 3), "budget_arm": out[Bname]["label"], "arms": {}}
for a, v in out.items():
    res["arms"][a] = dict(v, at={**{str(T): at(v, T) for T in (1, 2, 4, 8)}, "B": at(v, B)})
json.dump(res, open(sys.argv[2], "w"), indent=1)
print("budget", round(B, 2), "h =", out[Bname]["label"])
for a, v in sorted(res["arms"].items(), key=lambda kv: -kv[1]["at"]["B"]):
    print(f"{v['label']:24s} end {v['end_h']:6.2f}h  steps@1h {v['at']['1']:4d} @2h {v['at']['2']:4d} @4h {v['at']['4']:4d} @8h {v['at']['8']:4d} @B {v['at']['B']:4d}  final {v['score']:4d} {v['event']}")
