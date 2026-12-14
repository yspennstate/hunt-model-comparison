"""Pace of each arm from data/<arm>/steps.tsv: steps per hour over windows of reward_utc, and tokens per step."""
import csv, sys, os
from datetime import datetime

def t(s):
    s = s.strip().replace("Z", "")
    for f in ("%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s[:26], f)
        except ValueError:
            pass
    return None

root = sys.argv[1] if len(sys.argv) > 1 else "data"
arms = sys.argv[2:] or sorted(a for a in os.listdir(root) if a.endswith("_nl") or a.startswith("gem_") or a.startswith("cl_"))
for arm in arms:
    p = os.path.join(root, arm, "steps.tsv")
    if not os.path.exists(p):
        continue
    rows = [r for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t") if r.get("reward") in ("1", "1.0")]
    pts = [(int(r["step"].lstrip("s") or 0), t(r["reward_utc"]), r) for r in rows if t(r.get("reward_utc", ""))]
    pts.sort()
    if len(pts) < 2:
        print(arm, "n", len(pts)); continue
    out = [arm, "n=%d" % len(pts), "last=%s" % pts[-1][1].strftime("%H:%M")]
    for w in (25, 50):
        if len(pts) > w:
            a, b = pts[-w - 1], pts[-1]
            h = (b[1] - a[1]).total_seconds() / 3600
            tok = sum(int(x[2].get("in_tok") or 0) + int(x[2].get("out_tok") or 0) + int(x[2].get("helper_in_tok") or 0) + int(x[2].get("helper_out_tok") or 0) for x in pts[-w:]) / w
            out.append("last%d: %.1f st/h %.0fk tok/st" % (w, w / h if h else 0, tok / 1000))
    a, b = pts[0], pts[-1]
    h = (b[1] - a[1]).total_seconds() / 3600
    out.append("all: %.1f st/h" % ((len(pts) - 1) / h if h else 0))
    print("  ".join(out))
