"""Two figures for the one-page paper, from the final table analysis/owner-stop/result/summary.tsv.

fig_steps.pdf  : steps solved in a row per setting, with the per-step time limit (left) and without (right).
fig_tokens.pdf : tokens used per setting through its first miss (input with cache counted once, output with
                 reasoning), same two panels.
The four timed runs cut when the host ran out of Docker networks are in result/interruptions.tsv and are not drawn.
usage: python figs.py [path to summary.tsv]
"""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "analysis", "owner-stop", "result", "summary.tsv")
rows = list(csv.DictReader(open(src, encoding="utf-8"), delimiter="\t"))

FAM = {"Codex": "#257de0", "Claude": "#f47230", "Gemini": "#00b894"}  # categorical slots 1-3, fixed order
MARK = {"owner stop": " *", "provider limit": " †"}
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({"font.family": "serif", "font.size": 7.0, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "pdf.fonttype": 42})


def fam(r):
    return {"cx": "Codex", "cl": "Claude", "ge": "Gemini"}[r["arm"][:2]]


def label(r):
    s = r["label"]
    if fam(r) == "Gemini":
        s = "Gemini " + s
    return s + MARK.get(r["event"], "")


def tokens(r):
    return int(r["total_tokens"]) / 1e6


def panel(ax, sel, val, fmt, title, xmax):
    sel = sorted(sel, key=val)
    y = range(len(sel))
    ax.barh(y, [val(r) for r in sel], height=0.62, color=[FAM[fam(r)] for r in sel], edgecolor="white", linewidth=1)
    ax.set_yticks(list(y))
    ax.set_yticklabels([label(r) for r in sel])
    for i, r in zip(y, sel):
        ax.text(val(r) + xmax * 0.015, i, fmt(r), va="center", color=INK, fontsize=6.0)
    ax.set_xlim(0, xmax * 1.45)
    ax.set_title(title, fontsize=8, color=INK, loc="left")
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=6.3)


timed = [r for r in rows if r["day"] == "0"]
free = [r for r in rows if r["day"] == "1"]
steps = lambda r: int(r["score"])
for name, val, fmt, xl in (("fig_steps", steps, lambda r: "%d   %d s/step" % (steps(r), round(float(r["median_s"]))), "steps solved in a row (of 525)"),
                           ("fig_tokens", tokens, lambda r: "%.1f M   %dk/step" % (tokens(r), round(float(r["tokens_per_grade"]) / 1000)), "tokens used (millions)")):
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 1.85 if name == "fig_tokens" else 1.65), gridspec_kw={"width_ratios": [1, 1]})
    xm0, xm1 = max(val(r) for r in timed), max(val(r) for r in free)
    panel(axs[0], timed, val, fmt, "With a per-step time limit", xm0)
    panel(axs[1], free, val, fmt, "One day per step", xm1)
    for ax in axs:
        ax.set_xlabel(xl)
    if name == "fig_tokens":
        handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in FAM.values()]
        fig.legend(handles, list(FAM), loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
        fig.text(0.99, 0.02, "* stopped by the operator   † service limit", ha="right", fontsize=6, color=INK2)
    fig.tight_layout(rect=(0, 0.08 if name == "fig_tokens" else 0, 1, 1))
    fig.savefig(os.path.join(here, name + ".pdf"))
    fig.savefig(os.path.join(here, name + ".png"), dpi=200)
    plt.close(fig)
print("timed", len(timed), sum(map(steps, timed)), "free", len(free), sum(map(steps, free)),
      "total", sum(map(steps, rows)), "tokens", sum(int(r["total_tokens"]) for r in rows))
