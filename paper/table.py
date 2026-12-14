"""Write results_rows.tex (the body of Table 1) from the study's data/summary.tsv.

usage: python table.py <path to hunt-model-comparison/data>
A dagger marks a run still going (its count is a lower bound). Gemini input is uncached plus cache-read input,
so that every row counts all input; Codex and Claude input already includes the cached part.
"""
import csv, os, sys

data = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(data, "summary.tsv"), encoding="utf-8"), delimiter="\t"))
SKIP = ("cl_canary", "cl_canaryf", "subp_canary", "subp_canaryf")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def tex(s):
    return s.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_")


out = []
for timed in (True, False):
    sel = [r for r in rows if r["arm"] not in SKIP and (("no time limit" not in r["label"]) == timed)]
    sel.sort(key=lambda r: -int(r["consecutive_passed"] or 0))
    if not sel:
        continue
    out.append("\\multicolumn{5}{l}{\\emph{%s}}\\\\" % ("With the per-step time limits" if timed else "Without a time limit"))
    for r in sel:
        label = tex(r["label"].replace(", no time limit", ""))
        live = r["live_step"] not in ("", "-") or (r["arm"].startswith("gem") and not r["first_miss"])
        n = r["consecutive_passed"] + ("$^\\dagger$" if live else "")
        med = num(r["median_step_s"])
        tin = num(r["in_tok"])
        if r["arm"].startswith("gem") and tin is not None:
            tin += num(r["cached_tok"]) or 0
        tout = num(r["out_tok"])
        cells = [label, n, "%.0f" % med if med else "--",
                 "%.1f" % (tin / 1e6) if tin else "--", "%.0f" % (tout / 1e3) if tout else "--"]
        out.append(" & ".join(cells) + "\\\\")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_rows.tex"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print(len(out), "lines")
