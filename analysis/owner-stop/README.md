# OP126 at the stop on 14 December 2026

[One-page report](Long_Horizon_Benchmarking.pdf) · [Data and reading guide](Hunt_data.zip) · [All 20 settings](result/summary.tsv) · [Step records](result/steps.tsv)

The operator marked the comparison stopped at **21:33:41.896326830 UTC**. Grades are included by their recorded time. A GPT-6.3 helper run passed step 364 at 21:34:01, so its reported score remains 363. All four late Harbor rows are preserved. This cutoff is a reproducible reporting boundary, independent of the time it took the last processes to exit.

The study used one 525-step exact computation in 21 modules. In the main comparison 20 settings earned **2,153 consecutive passes** in total, counting each setting separately. Nine timed settings contributed 456 and eleven extended settings contributed 1,697. The accounting includes 2,163 grades through the first miss. Later modules supplied another 15 passes from Carbon after a miss on step 12. Four timed trials that exhausted Docker networks are [listed separately](result/interruptions.tsv). The archives preserve the preliminary trials as well.

| First stopping event | Runs |
| --- | ---: |
| Step deadline | 8 |
| Grade zero without timeout | 2 |
| Service limit | 4 |
| Operator cutoff before a miss | 6 |

A successful grade stands even if accompanied by a client warning. A quota interruption cannot establish the solver's limit. The configured time ceiling was one day per step in extended runs. Table labels describe configured helpers. For example, the timed GPT-6.3 high helper setting has no recorded helper usage.

## Comparing equal work

The four extended Codex settings all passed steps 1–333. The [matched table](result/matched.tsv) uses only these steps, including verification time. This matters because the tasks get harder along the chain. A shorter run can have a lower total simply by stopping earlier.

| Setting | Tokens | Elapsed seconds |
| --- | ---: | ---: |
| GPT-6.2 solo | 31,575,764 | 36,075.666 |
| GPT-6.3 solo | 31,205,660 | 45,339.616 |
| GPT-6.2 with helper | 117,249,155 | 38,813.350 |
| GPT-6.3 with helper | 64,459,813 | 39,741.441 |

GPT-6.3 with helpers used 45.0% fewer recorded tokens than GPT-6.2 with helpers for this prefix. The solo settings differed by 1.17% in tokens. Each cell is a single observation with differing start times, settings and host load. This experiment cannot isolate model quality or memory effects.

## Audit and scope

- The reported total of 701,237,816 tokens covers the 2,163 main grades, including ten misses. Count cached input once. Include separately recorded retries. A recorded reasoning subtotal may already be inside output.
- The [independent tally](result/audit.json) agrees with the first-miss scores for all 24 comparison and interrupted settings. Terminal provider or rollout records cover 2,160 of 2,163 included steps. Three timed Claude misses use the best available session counters. Treat these totals as measured client records, with limited precision in those three rows. Costs billed by the providers were unavailable.
- The original step tables have provisional helper attribution. Consult the normalized step table and the first role in each pseudonymous Codex session. Per-model Claude totals accumulate during a step. Read the terminal total once. Some client results include more than the main model.
- The three original archives preserve timing, grades, client events and load samples, with pseudonyms in place of session IDs. The PDFs and the ZIP exclude solver conversations, sign-in data and the answer key. The ZIP also contains an expanded copy of the original tables. See [the guide](notes.txt) for file conventions.
- The existing top-level data, reports and paper directories document earlier snapshots. This directory contains the final cutoff analysis. Keep it distinct from the future Brain experiment.

## Recheck offline

Copy this directory to an empty working location with Python 3.9 (the version used to reproduce the tables) or newer. Check the hashes in `SHA256SUMS`. Inside the disconnected environment run `python -B reproduce.py`. This recalculates the scores and independently checks the included grades and available usage counters. It compares the normalized tables to their pinned versions without overwriting them. The report renderer uses PyMuPDF. To rebuild the paired copy, supply the original five-page Math Brain report as `front.pdf` with SHA-256 `9df22771f1601838a6772434cd443a8233ce51d8e91b0c5716976d69134aaef2`. After restoring that input, run `python -B note_layout.py` on a separate copy. The paired report preserves pages 1–4 of the earlier document. The original is only needed for that rendering check.
