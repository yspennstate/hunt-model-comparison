"""plot.py [data_dir] : paper/fig_progress.pdf - steps passed in a row against elapsed time.
Left panel: runs with the per-step time limits. Right panel: runs with the limit lifted to one day."""
import csv, os, sys, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(repo, "data")
C63, C62, OP, FA, GE = "#1f4e79", "#b5651d", "#5a7d2a", "#8c2d19", "#7a3e8e"
TIMED = [("cx63u", "GPT-6.3 ultra, helper", C63, "-"), ("cx63nu", "GPT-6.3 ultra", C63, "--"),
         ("cx63h", "GPT-6.3 high, helper", C63, ":"),
         ("cx62u", "GPT-6.2 ultra, helper", C62, "-"), ("cx62nu", "GPT-6.2 ultra", C62, "--"),
         ("cx62nx", "GPT-6.2 xhigh", C62, ":"),
         ("cl_opus55h", "Opus 5.5 high", OP, "-"), ("cl_fableh", "Fable 5.2 high", FA, "-")]
NOLIM = [("cx63u_nl", "GPT-6.3 ultra, helper", C63, "-"), ("cx63nu_nl", "GPT-6.3 ultra", C63, "--"),
         ("cx62u_nl", "GPT-6.2 ultra, helper", C62, "-"), ("cx62nu_nl", "GPT-6.2 ultra", C62, "--"),
         ("cl_opus55m_nl", "Opus 5.5 max", OP, "-"), ("cl_opus55_adv", "Opus 5.5 max, Fable advisor", OP, ":"),
         ("cl_fable_nl", "Fable 5.2 max", FA, "-"), ("cl_fable_sub", "Fable 5.2 max, Sonnet helper", FA, ":"),
         ("gem_neonhigh_raw", "Gemini Neon high", GE, "-"), ("gem_neonxh_raw", "Gemini Neon xhigh", GE, "--"),
         ("gem_best_raw", "Gemini Carbon high", GE, ":")]


def series(a):
    p = os.path.join(DATA, a, "steps.tsv")
    if not os.path.exists(p):
        return None
    rows = [r for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")
            if r.get("reward") not in (None, "", "pending")]
    if not rows:
        return None
    t = lambda s: dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    start = "first_file_utc" if "first_file_utc" in rows[0] else "start_utc"
    end = "reward_utc" if "reward_utc" in rows[0] else "end_utc"
    t0 = t(rows[0][start])
    xs, ys, n = [0.0], [0], 0
    for r in rows:
        if float(r["reward"]) != 1.0:
            break
        n += 1
        xs.append((t(r[end]) - t0).total_seconds() / 3600)
        ys.append(n)
    return xs, ys


fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.6), sharey=True)
for ax, arms, title in [(axes[0], TIMED, "with the time limits"), (axes[1], NOLIM, "without a time limit")]:
    for a, label, c, ls in arms:
        s = series(a)
        if s:
            ax.step(s[0], s[1], where="post", color=c, ls=ls, lw=1.1, label=label)
            if os.path.exists(os.path.join(DATA, a, "CUT_INFRA")):
                ax.plot(s[0][-1], s[1][-1], marker="^", color=c, ms=3.5)
    ax.set_title(title, fontsize=7)
    ax.set_xlabel("hours since the first step")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.legend(fontsize=5, frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    for item in [ax.xaxis.label, ax.yaxis.label] + ax.get_xticklabels() + ax.get_yticklabels():
        item.set_fontsize(7)
axes[0].set_ylabel("steps passed in a row", fontsize=7)
fig.tight_layout()
fig.savefig(os.path.join(repo, "paper", "fig_progress.pdf"))
fig.savefig(os.path.join(repo, "paper", "fig_progress.png"), dpi=200)
print("wrote fig_progress")
