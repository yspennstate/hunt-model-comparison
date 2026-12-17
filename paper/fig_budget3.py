"""2x2 figure: steps vs hours (all; Claude+Gemini zoom), minutes per step vs hours, cumulative tokens vs hours."""
import csv, io, json, sys, zipfile, datetime as dt
import matplotlib
matplotlib.use("Agg"); matplotlib.rcParams["pdf.fonttype"] = 42
import matplotlib.pyplot as plt
d = json.load(open(sys.argv[1])); B = d["budget_h"]
z = zipfile.ZipFile(sys.argv[2])
steps = list(csv.DictReader(io.StringIO(z.read("results/steps.tsv").decode()), delimiter="\t"))
ts = lambda s: dt.datetime.fromisoformat(s).timestamp()
col = lambda a: "#2b7bd6" if a.startswith("cx") else ("#ef7b3a" if a.startswith("cl") else "#1aa38a")
ls = {"cx62nu_nl": "-", "cx62u_nl": "--", "cx63nu_nl": "-.", "cx63u_nl": ":",
      "cl_opus55m_nl": "-", "cl_fable_sub": "--", "cl_fable_nl": "-.", "cl_opus55_adv": ":",
      "gem_neonhigh": "-", "gem_neonxh": "--", "gem_best": ":"}
pace, tok, tokB = {}, {}, {}
for a in d["arms"]:
    rs = sorted((r for r in steps if r["arm"] == a and r["utc"]), key=lambda r: int(r["step"]))
    t0 = ts(rs[0]["utc"]) - float(rs[0]["seconds"])
    xs, ps, cs, c = [], [], [], 0.0
    for r in rs:
        h = (ts(r["utc"]) - t0) / 3600
        c += float(r["observed_total"] or 0)
        xs.append(h); ps.append(float(r["seconds"] or 0) / 60); cs.append(c / 1e6)
    pace[a] = (xs, ps); tok[a] = (xs, cs)
    tokB[a] = max([y for x, y in zip(xs, cs) if x <= B] or [0])
fig, axs = plt.subplots(2, 2, figsize=(7.2, 4.9))
order = sorted(d["arms"].items(), key=lambda kv: -kv[1]["score"])
for k, ax in enumerate(axs[0]):
    for a, v in order:
        if k == 1 and a.startswith("cx"):
            continue
        xs = [0] + v["curve_h"]
        ax.step(xs, range(len(xs)), where="post", color=col(a), ls=ls[a], lw=1.2,
                label=f"{v['label']} ({v['at']['B']})")
    ax.set_ylabel("steps passed in a row", fontsize=7.5, labelpad=7)
axs[0][0].set_title("(a) Steps passed, all runs without a per-step limit", fontsize=8)
axs[0][1].set_title("(b) The same, Claude and Gemini only", fontsize=8)
for a, v in order:
    xs, ps = pace[a]
    axs[1][0].plot(xs, ps, color=col(a), ls=ls[a], lw=0.9, marker="." if not a.startswith("cx") else None, ms=2.5)
    xs, cs = tok[a]
    axs[1][1].plot(xs, cs, color=col(a), ls=ls[a], lw=1.2)
axs[1][0].set_yscale("log"); axs[1][0].set_ylabel("minutes for the step", fontsize=7.5, labelpad=7)
axs[1][0].set_title("(c) Time taken by each step", fontsize=8)
axs[1][1].set_ylabel("tokens used so far (millions)", fontsize=7.5, labelpad=7)
axs[1][1].set_title("(d) Tokens used", fontsize=8)
for ax in axs.flat:
    ax.axvline(B, color="0.3", lw=0.8, ls=(0, (2, 2)))
    ax.set_xlim(0, 12.8); ax.tick_params(labelsize=6.5); ax.grid(alpha=0.25, lw=0.5)
    ax.set_xlabel("hours since the run started", fontsize=7.5, labelpad=4)
h, l = axs[0][0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=4, fontsize=6.2, frameon=False, bbox_to_anchor=(0.5, -0.07))
fig.tight_layout(w_pad=2.0, h_pad=1.6)
fig.savefig(sys.argv[3], bbox_inches="tight")
json.dump({a: round(v, 2) for a, v in tokB.items()}, open(sys.argv[4], "w"), indent=1)
print({d["arms"][a]["label"]: round(v, 1) for a, v in tokB.items()})
