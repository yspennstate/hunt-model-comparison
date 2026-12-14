cd ~/zh && cat > zh_table.py <<'PYEOF'
"""zh_table.py <zh.tsv> : per-module dependence table from a zh.py run. Prints counts only, never an answer.

A step id looks like s014-f01-rc4-20261203-h06-sensor-recovery-11-block-001: the module is everything between the
front and '-block-', the block is the trailing number. For each module: how many blocks, how many changed their answer
and failed grading when one digit of the newest earlier answer was changed (dep), how many did not change (nodep),
how many had no earlier answer (start), and how many could not be judged (real solve failed, or the changed run crashed).
"""
import csv, re, sys
from collections import OrderedDict

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
mods = OrderedDict()
for r in rows:
    m = re.match(r"s\d+-(f\d+)-(.*)-block-(\d+)$", r["step"])
    key = (r["front"], m.group(2) if m else r["step"])
    d = mods.setdefault(key, {"n": 0, "dep": 0, "nodep": [], "start": 0, "unjudged": 0})
    d["n"] += 1
    blk = m.group(3) if m else "?"
    if not r["reward_real"].startswith("1.0") or ":" in r["reward_real"]:
        d["unjudged"] += 1
    elif r["changed_off"] == "no_history":
        d["start"] += 1
    elif r["changed_off"] == "yes" and r["rc_off"] == "0" and r["reward_off"].startswith("0"):
        d["dep"] += 1
    elif r["changed_off"] == "NO":
        d["nodep"].append(blk)
    else:
        d["unjudged"] += 1
print("front\tmodule\tblocks\tdepends\tdoes_not\tno_history\tunjudged\tblocks_not_depending")
tot = [0, 0, 0, 0, 0]
for (f, mod), d in mods.items():
    nd = len(d["nodep"])
    print(f"{f}\t{mod}\t{d['n']}\t{d['dep']}\t{nd}\t{d['start']}\t{d['unjudged']}\t{','.join(d['nodep'])}")
    for i, v in enumerate((d["n"], d["dep"], nd, d["start"], d["unjudged"])):
        tot[i] += v
print(f"TOTAL\t{len(mods)} modules\t{tot[0]}\t{tot[1]}\t{tot[2]}\t{tot[3]}\t{tot[4]}\t")

PYEOF
python3 zh_table.py chainF_full.tsv | tail -14 | cut -c1-200
