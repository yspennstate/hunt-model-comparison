# Reproducing the 14 December 2026 hunt note

The PDF and the two metric tables use the same observation cutoff of 16:55 UTC on 14 December. It was a study of agent settings on one version of the same task. Each setting was observed once. Ten of the twenty included runs had yet to record a miss. Their counts are lower bounds, and start times differ.

## Reproduction

Run the following commands from this directory, with the network disabled. They read numeric records only. They require Python 3.9 or newer with the standard library. No credentials, model calls, solver, container or extra checkout are needed.

```sh
python3 -B -m unittest -v test_measure
python3 -B measure.py source01.zip 2026-12-14T16:55:00Z fresh.json
```

The last argument names a new file. The program refuses to overwrite an existing one. The JSON contains the unrounded observations. Compare its matched, exclusions, source and cutoff fields with `cutoff.json`. In `summary.tsv` the day column selects one day per step. The sec field gives the median and total_sec the sum of measured wall seconds.

## What counts

1. Accept graded steps in chronological step order, beginning at 1. Include a graded step only if its end or reward timestamp is at or before the cutoff. The first zero ends the streak and contributes to time and token use. All later records are left out of these measures.
2. Treat a machine interruption separately. The four interrupted attempts had reached 9, 66, 23 and 22 steps. Their names and counts appear in `cutoff.json`. Eight of the nine timed attempts reached a time limit. The other missed step 28. Carbon missed step 12 and continued. Its measurements stop at step 12.
3. On the Harbor runs use main input, main output and both helper fields. Cached reads and reasoning already counted in these fields must be counted once. For Gemini count reported input plus output and the separate cache-read field for every recorded try. Insist on a complete set of tries per covered step. Token records stop after 34 of 39 steps and 21 of 28 steps in the two Neon runs. The means use 34 and 21. Neither total is a full-run estimate.
4. The two budgets give 456 and 1,091 consecutive passes over 9 and 11 runs, respectively. The sum of streaks is 1,547 over 1,557 graded attempts including first misses. Over the same 200 steps, GPT-6.2 used 20,399,728 tokens alone and 79,913,614 with a helper. GPT-6.3 used 19,406,445 alone and 41,485,355 with a helper. These single pairs do not identify a causal helper effect.

## What the archive contains

The 34 ZIP members are a projection of the working export, including results created since commit 77bb27d3bd1e9a41b3f4e521e71c7dfc6f5e2a75. The original working capture had SHA-256 7cc54aa1da79c10bfba6b014385b34234cff0d6d674ff8a5ab844cf378561d66. The projected ZIP has SHA-256 8fef9d372ff653efb4b1850309581f60141721e862a57298f7ab45010ff2c6e8. Its manifest binds each data member to its own hash. The stored TOML reproduces only the step budgets. It cannot launch a hunt. The history table contains reward indicators only.

The retained fields reproduce the scores, times, counted tokens, cutoffs, comparison pairs, and exclusions of the full calculation. The analysis makes a second pass over split text to check each included streak, median and token sum. Checks cover missing and repeated IDs, missing counters, retries, self-inconsistent totals, invalid times, infrastructure interruptions and a later correct step after a miss. The archive leaves out solutions, private mail, raw machine logs, model transcripts and network probes. Missing telemetry here says nothing about connectivity. CPU, GPU, memory and dollar totals cannot be reconstructed from this projection.

The reference solution and empty control were evaluated on Harbor 0.24. The model benchmark used Harbor 0.27 for Codex and Claude and a different driver for Gemini. A subsequent review found ambiguous wording and a failure to validate prior work in the graders for steps 453 through 475. None of the included streaks reached these steps. Future tests with repaired graders need their own task identity and new evidence. Retain this dated result as a record of the earlier version.
