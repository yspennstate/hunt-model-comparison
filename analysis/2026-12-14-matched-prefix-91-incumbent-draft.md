# OP126 hard: matched prefix for the incumbent one-page draft
14 December 2026; 14:30 Jerusalem data snapshot e9c140ac071db371f149fdfef856fd66aa5f0a47. Internal note for the existing writer, not a competing manuscript or release.

| Saved arm | Common consecutive solved steps | Summed recorded step wall seconds | Main + helper total tokens |
|---|---:|---:|---:|
| cx63nu_nl | 91 | 11527.6 | 10039840 |
| cx63u_nl | 91 | 10785.4 | 21158058 |
| cx62nu_nl | 91 | 9020.7 | 10841803 |
| cx62u_nl | 91 | 10241.3 | 41929524 |

Recomputed from the four pinned data/<arm>/steps.tsv files, verifying reward=1 and ordered s0001–s0091 in each. Sum step_wall_s separately from in_tok+out_tok+helper_in_tok+helper_out_tok. Do not add cached/reasoning again and do not treat unreported helper reasoning as zero. For 6.3, helper allowed had 6.44% lower summed time with 2.107× tokens at matched work; for 6.2, 13.53% higher summed time with 3.867× tokens. One trajectory per condition; not a causal effect, final 525-step ranking, or replicated comparison. Long-limit arms documented as finite 86,400-second caps, not literally unlimited. Model trials documented as Harbor 0.27; certification uses the distinct 0.24 lane. Label effective config only where verified. Keep infrastructure-cut cases in raw data, exclude from headline comparisons; preserve right-censoring and use matched depths. A cumulative recorded-step time plot and a matched-prefix token plot are directly supported. No manuscript, contact, extra tests or job launch.
