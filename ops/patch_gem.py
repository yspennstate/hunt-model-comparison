"""Render the Gemini arms from data/gem_*_raw/steps.tsv (bf06's driver format) in report.py."""
p = "ops/report.py"
s = open(p, encoding="utf-8").read()
old = ', "gem_neonhigh": "Gemini Neon high", "gem_neonxh": "Gemini Neon extra high", "gem_best": "Gemini, best other model"}'
assert s.count(old) == 1
s = s.replace(old, "}\nGEM = {\"gem_neonhigh_raw\": \"Gemini 4 Neon high, no time limit\", \"gem_neonxh_raw\": \"Gemini 4 Neon extra high, no time limit\",\n       \"gem_best_raw\": \"Gemini 4 Carbon high, no time limit\"}")
anchor = 'with open(os.path.join(repo, "data", "summary.tsv")'
assert s.count(anchor) == 1
block = '''for a, label in GEM.items():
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
    npass = sum(1 for r in rows if num(r.get("reward")) == 1.0)
    walls = [num(r.get("wall_s")) for r in rows if r.get("wall_s")]
    med = st.median(walls) if walls else 0
    miss = next((r["step"] for r in rows if num(r.get("reward")) != 1.0), "")
    state = f"first miss at {miss}" if miss else f"last graded {rows[-1]['step']}"
    summ.append([a, label, len(rows), streak, miss, "-", round(med, 1), 0, 0, 0, 0])
    lines.append(f"<li><b>{label}</b>: {streak} of 525 passed in a row, {state}; {npass} of {len(rows)} graded steps passed "
                 f"(this driver goes on after a miss). Median step {med:.0f} s. Tokens: not yet recorded for Gemini.</li>")

'''
s = s.replace(anchor, block + anchor)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
