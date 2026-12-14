"""Two figures for the one-page paper, from the study's data/summary.tsv.

fig_steps.pdf  : steps solved in a row per agent, with the per-step time limit (left) and without (right).
fig_tokens.pdf : tokens used per agent (input incl. cached, plus output), same two panels.
Left out: 2-step canaries, and the four timed runs cut at 08:45Z when the box ran out of Docker network
address pools (data/<arm>/CUT_INFRA); their raw files stay in the repository.
usage: python figs.py <path to hunt-model-comparison/data>
"""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = sys.argv[1]
here = os.environ.get("HMC_OUT") or os.path.dirname(os.path.abspath(__file__))
SNAP = os.environ.get("HMC_SNAPSHOT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary_1430.tsv"))  # frozen 14:30 IL snapshot (study commit e9c140a)
rows = list(csv.DictReader(open(SNAP, encoding="utf-8"), delimiter="\t"))
rows = [r for r in rows if "canary" not in r["arm"] and not os.path.exists(os.path.join(data, r["arm"], "CUT_INFRA"))]

FAM = {"Codex": "#257de0", "Claude": "#f47230", "Gemini": "#00b894"}  # categorical slots 1-3, fixed order
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({"font.family": "serif", "font.size": 7.0, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "pdf.fonttype": 42})


def fam(r):
    return r["label"].split()[0]


def short(r):
    s = r["label"].replace(", no time limit", "").replace("Codex ", "").replace("Claude ", "").replace("Gemini 4 ", "Gemini ")
    return s.replace("helper on", "helper").replace("helper allowed", "helper").replace("no helper", "solo")


def live(r):
    return r["live_step"] not in ("", "-") or (r["arm"].startswith("gem") and not r["first_miss"])


def tokens(r):
    t = float(r["in_tok"] or 0) + float(r["out_tok"] or 0)  # in includes cached input, out includes thinking, for every family
    return t / 1e6


def panel(ax, sel, val, fmt, title, xmax):
    sel = sorted(sel, key=val)
    y = range(len(sel))
    ax.barh(y, [val(r) for r in sel], height=0.62, color=[FAM[fam(r)] for r in sel], edgecolor="white", linewidth=1)
    ax.set_yticks(list(y))
    ax.set_yticklabels([short(r) + (" *" if live(r) else "") for r in sel])
    for i, r in zip(y, sel):
        ax.text(val(r) + xmax * 0.015, i, fmt(r), va="center", color=INK, fontsize=6.5)
    ax.set_xlim(0, xmax * 1.62)
    ax.set_title(title, fontsize=8, color=INK, loc="left")
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=6.3)


timed = [r for r in rows if "no time limit" not in r["label"]]
free = [r for r in rows if "no time limit" in r["label"]]
for name, val, fmt, xl in (("fig_steps", lambda r: int(r["consecutive_passed"] or 0), lambda r: "%d   %s s/step" % (int(r["consecutive_passed"] or 0), r["median_step_s"].split(".")[0]), "steps solved in a row (of 525)"),
                           ("fig_tokens", tokens, lambda r: "%.1f M   %dk/step" % (tokens(r), round(tokens(r) * 1000 / max(1, int(r["graded"] or 1)))), "tokens used (millions)")):
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.0 if name == "fig_tokens" else 1.75), gridspec_kw={"width_ratios": [len(timed), len(free)]})
    xm = max(val(r) for r in rows)  # one scale for both panels, so bars compare across them
    panel(axs[0], timed, val, fmt, "With a per-step time limit", xm)
    panel(axs[1], free, val, fmt, "Without a time limit", xm)
    for ax in axs:
        ax.set_xlabel(xl)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in FAM.values()]
    if name == "fig_tokens":
        fig.legend(handles, list(FAM), loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
    if name == "fig_tokens":
        fig.text(0.99, 0.005, "* still running", ha="right", fontsize=6, color=INK2)
    fig.tight_layout(rect=(0, 0.08 if name == "fig_tokens" else 0, 1, 1))
    fig.savefig(os.path.join(here, name + ".pdf"))
    fig.savefig(os.path.join(here, name + ".png"), dpi=200)
    plt.close(fig)
print("timed", len(timed), "free", len(free), "total steps", sum(int(r["consecutive_passed"] or 0) for r in rows))
