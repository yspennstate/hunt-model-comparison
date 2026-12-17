import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = json.load(open(sys.argv[1])); B = d["budget_h"]
col = lambda a: "#2b7bd6" if a.startswith("cx") else ("#ef7b3a" if a.startswith("cl") else "#1aa38a")
ls = {"cx62nu_nl": "-", "cx62u_nl": "--", "cx63nu_nl": "-.", "cx63u_nl": ":",
      "cl_opus55m_nl": "-", "cl_fable_sub": "--", "cl_fable_nl": "-.", "cl_opus55_adv": ":",
      "gem_neonhigh": "-", "gem_neonxh": "--", "gem_best": ":"}
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6))
for k, ax in enumerate(axs):
    for a, v in sorted(d["arms"].items(), key=lambda kv: -kv[1]["score"]):
        if k == 1 and a.startswith("cx"):
            continue
        xs = [0] + v["curve_h"]; ys = list(range(len(xs)))
        ax.step(xs, ys, where="post", color=col(a), ls=ls.get(a, "-"), lw=1.3,
                label=f"{v['label']} ({v['at']['B']})")
    ax.axvline(B, color="0.3", lw=0.8, ls=(0, (2, 2)))
    ax.set_xlabel("hours since the run started", fontsize=8)
    ax.tick_params(labelsize=7); ax.set_xlim(0, 12.8)
    ax.grid(alpha=0.25, lw=0.5)
axs[0].set_ylabel("steps passed in a row", fontsize=8)
axs[0].set_title("All runs without a per-step limit", fontsize=8.5)
axs[1].set_title("Claude and Gemini only (vertical axis zoomed)", fontsize=8.5)
axs[1].text(B, axs[1].get_ylim()[1] * 0.97, f" {B:.2f} h", fontsize=7, va="top", ha="right")
h, l = [], []
for ax in axs:
    hh, ll = ax.get_legend_handles_labels()
    for a_, b_ in zip(hh, ll):
        if b_ not in l:
            h.append(a_); l.append(b_)
fig.legend(h, l, loc="lower center", ncol=4, fontsize=6.3, frameon=False, bbox_to_anchor=(0.5, -0.17))
fig.tight_layout()
fig.savefig(sys.argv[2], bbox_inches="tight")
print("ok")
