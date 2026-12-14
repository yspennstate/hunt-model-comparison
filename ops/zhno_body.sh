cd ~/zh && cat > zhno_check.py <<'PYEOF'
"""zhno_check.py <hunt_dir> <zh.tsv> : for every row where the one-digit change left the answer unchanged (off=NO),
say whether the step's instruction names any /app file that the previous step's instruction also names (a file the
step before could have written) and whether the previous step writes an answer file the zh change would not touch.
Prints paths and verdicts only, never file contents."""
import csv, os, re, sys

hunt, tsv = sys.argv[1], sys.argv[2]
steps = sorted(os.listdir(os.path.join(hunt, "steps")))
idx = {s: i for i, s in enumerate(steps)}
P = re.compile(r"/app/[A-Za-z0-9_./-]+\.json")

def paths(s):
    p = os.path.join(hunt, "steps", s, "instruction.md")
    return set(m.rstrip(".") for m in P.findall(open(p, encoding="utf-8").read())) if os.path.exists(p) else set()

def static(path):
    rel = path[len("/app/"):]
    for root, _, files in os.walk(os.path.join(hunt, "environment")):
        for f in files:
            if os.path.join(root, f).replace("\\", "/").endswith(rel):
                return True
    return False

rows = [r for r in csv.DictReader(open(tsv, encoding="utf-8"), delimiter="\t") if r["changed_off"] == "NO"]
print("step\tshared_with_prev\tprev_nonstandard_answer\tverdict")
for r in rows:
    s = r["step"]
    i = idx.get(s)
    if i is None or i == 0:
        print(f"{s}\t-\t-\tno previous step"); continue
    mine, prev = paths(s), paths(steps[i - 1])
    shared = sorted(p for p in mine & prev if not static(p))
    odd = sorted(p for p in prev if not re.search(r"answer\d*\.json$", p) and re.search(r"/(a\d+|out\w*|result\w*)\.json$", p))
    if shared and any(not re.search(r"answer\d*\.json$", p) for p in shared):
        v = "NOT TESTED: reads a non-answerN file the step before names"
    elif shared:
        v = "CHECK: names an answer file the step before names, yet unchanged"
    else:
        v = "independent of the step before (names none of its files)"
    print(f"{s[:40]}\t{len(shared)}\t{len(odd)}\t{v}")

PYEOF
python3 zhno_check.py ~/zh/chainF/c629-chainF-289 chainF_full.tsv > zhno.out; awk -F'\t' 'NR>1{print $4}' zhno.out | sort | uniq -c; grep -E "NOT TESTED|CHECK" zhno.out | head -12
