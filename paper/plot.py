"""plot.py : paper/fig_progress.pdf - steps passed in a row against elapsed time, one line per arm."""
import csv, os, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = [("cx63u", "GPT-6.3, ultra", "#1f4e79", "-"), ("cx63h", "GPT-6.3, high", "#1f4e79", "--"),
        ("cx62u", "GPT-6.2, ultra", "#b5651d", "-"), ("cx62x", "GPT-6.2, xhigh", "#b5651d", "--"),
        ("cl", "Claude", "#5a7d2a", "-"), ("gem", "Gemini", "#7a3e8e", "-")]


def series(a):
    p = os.path.join(repo, "data", a, "steps.tsv")
    if not os.path.exists(p):
        return None
    rows = [r for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t") if r["reward"] != "pending"]
    if not rows:
        return None
    t = lambda s: dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    t0 = t(rows[0]["first_file_utc"])
    xs, ys, n = [0.0], [0], 0
    for r in rows:
        if float(r["reward"]) != 1.0:
            break
        n += 1
        xs.append((t(r["reward_utc"]) - t0).total_seconds() / 3600)
        ys.append(n)
    return xs, ys


fig, ax = plt.subplots(figsize=(3.4, 2.3))
for a, label, c, ls in ARMS:
    s = series(a)
    if s:
        ax.step(s[0], s[1], where="post", color=c, ls=ls, lw=1.2, label=label)
ax.set_xlabel("hours since the first step")
ax.set_ylabel("steps passed in a row")
ax.set_ylim(bottom=0)
ax.set_xlim(left=0)
ax.legend(fontsize=6, frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
for item in [ax.xaxis.label, ax.yaxis.label] + ax.get_xticklabels() + ax.get_yticklabels():
    item.set_fontsize(7)
fig.tight_layout()
fig.savefig(os.path.join(repo, "paper", "fig_progress.pdf"))
fig.savefig(os.path.join(repo, "paper", "fig_progress.png"), dpi=200)
print("wrote fig_progress")
