"""Fill the Gemini token columns of summary_1430.tsv from the full per-try logs.

For each Gemini run, sum every try (failed tries included) of the steps graded by the
snapshot (the first `graded` steps). Gemini's client reports input without the part read
from its cache and output with its thinking already inside it, so:
  in_tok = input + cache_read, cached_tok = cache_read, out_tok = output, reasoning_tok = thinking.
That is the footing of the Codex and Claude rows (input includes cached input).
Usage: python gem_tokens_at_snapshot.py <repo data dir>
"""
import csv
import os
import sys

data = sys.argv[1]
snap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary_1430.tsv")
rows = list(csv.DictReader(open(snap, encoding="utf-8"), delimiter="\t"))
cols = list(rows[0].keys())
for r in rows:
    if not r["arm"].startswith("gem"):
        continue
    n = int(r["graded"])
    keep = {"s%04d" % i for i in range(1, n + 1)}
    tot = {"input": 0, "output": 0, "thinking": 0, "cache_read": 0}
    tries = 0
    for t in csv.DictReader(open(os.path.join(data, r["arm"], "tokens.tsv"), encoding="utf-8"), delimiter="\t"):
        if t["step"] in keep and t["input"]:
            tries += 1
            for k in tot:
                tot[k] += int(float(t[k] or 0))
    r["in_tok"] = str(tot["input"] + tot["cache_read"])
    r["cached_tok"] = str(tot["cache_read"])
    r["out_tok"] = str(tot["output"])
    r["reasoning_tok"] = str(tot["thinking"])
    print(r["arm"], "steps", n, "tries", tries, "total %.2f M" % ((tot["input"] + tot["cache_read"] + tot["output"]) / 1e6))
w = csv.DictWriter(open(snap, "w", encoding="utf-8", newline="\n"), fieldnames=cols, delimiter="\t", lineterminator="\n")
w.writeheader()
w.writerows(rows)
