# A State-of-the-Art Long-Horizon Benchmark: 525 Chained Computational Steps for Codex, Claude and Gemini

How far can an agent go before its first error or timeout? We compare twenty settings on the same sequence of 525 exact computations. With a deadline for each step, the longest run of correct answers was 144. With a day allowed for each step, the longest was 407 when the experiment stopped. Giving the eleven extended runs equal time reduces the leading score to 359. Four of them completed the same first 333 steps, using between 31.2 and 117.2 million recorded tokens. Each setting was run once. These observations describe one task and one set of stopping conditions.

**[Read the paper](editions/v2/main.pdf)** · [LaTeX source](editions/v2/main.tex) · [Build instructions](editions/v2/README.md#reading-and-rebuilding) · [Table of notation](editions/v2/main.pdf#page=7) · [Zenodo](https://doi.org/10.5281/zenodo.25422735)

## Data and reproduction

[Final stop report](analysis/owner-stop/Long_Horizon_Benchmarking.pdf) · [Metrics](analysis/owner-stop/Hunt_data.zip) · [Replay and cutoff](analysis/owner-stop/README.md)

The comparison ended on 14 December 2026 at 21:33:41 UTC. The twenty runs produced 2,163 grades, including 2,153 passes. The score for each run starts at step 1. The comparison excludes four interrupted trials. The analysis uses the final records.

## What a step asks

A step specifies an object and an exact output. The solver chooses the method. Examples include counting matchings under parity constraints, finding the largest score of a support and counting the ties, and grouping words that differ only by rotation.

## The hunt

`hunt/op126-v2-hard/` holds the task as the agents see it: `task.toml`, the image definition in
`environment/`, and the 525 step texts in `steps/sNNNN/instruction.md`. The reference solutions and the
graders are not in this repository.

- 525 steps in 21 modules of 25. Within a module each step reads the answer the step before wrote, so a
  wrong answer prevents credit for the remaining steps in that module. A module's first step does not read the previous
  module (none of the 20 module-start step texts names an earlier module's folder).
- Each step is graded by its own program, which recomputes the answer exactly. The reference solution
  scores 1.0 on every step and an empty agent scores 0.0.
- All runs use the shorter ("hard") step text. It states no time limit, and on modules 1-9, 11-17 and 20
  it leaves out at least one other sentence of the full text on every step; on modules 10, 18, 19 and 21
  it leaves out only the time-limit sentence.
- A run's score is the number of steps it solves in a row from step 1. A Harbor run (Codex, Claude) stops
  at its first miss. The Gemini driver goes on to the next module after a miss; those later passes are
  reported separately and are not part of the score.

`data/zero_history/` holds a check that needs no model: run the reference solution, change the files the
previous step wrote, and run it again. On op126 every step inside a module gives a different answer
(it depends on the step before), and the first steps of modules 2 and 3 give the same answer. With the
changed history left on disk, the grader still gives 0.0 (checked on steps 2 to 6), so it does not
recompute from the history the agent leaves behind.

## The runs

Each Codex and Claude agent runs in a Harbor container with 4 cores, 8 GB of memory and no internet; it
reaches only its own model's servers, checked at the start of every run. The Gemini agents run in a
container built from the same image, reaching only Google's model servers through a relay.

| Family | Arms | Settings |
|---|---|---|
| Codex (Codex CLI) | gpt-6.3 and gpt-6.2 | ultra, xhigh and high; with and without the helper agent |
| Claude (Claude Code) | Opus 5.5 and Fable 5.2 | high and max; Opus with a Fable advisor; Fable with a Sonnet helper |
| Gemini (Gemini CLI) | Gemini 4 Neon and Carbon | Neon high, Neon extra high, Carbon high |

### Timing

1. With a time limit per step, set between 24 and 480 seconds when the task was built.
2. With one day per solver step. The operator stopped six unbroken streaks. Four Claude settings had reached service limits and Carbon had already missed a grade.

The earlier snapshot in `data/summary.tsv` has one row per arm: steps graded, steps solved in a row, the first miss, the step
running now, the median seconds a step, input, cached, output and reasoning tokens, and its state (first miss and why, cut by the machine, or still working). Each arm's folder
under `data/` has `steps.tsv` (one row per step), `docker_stats.tsv` (machine use) and `netprobe.txt` (the
network check). `reports/` holds interim progress reports and figures.

Tokens (Codex arms): `in_tok` counts every input token sent to the model, including the part served from the provider's prompt
cache; `cached_tok` is that cached part (already inside `in_tok`, not added to it). For Codex arms with the
helper, `in_tok` and `out_tok` include the helper's tokens; `cached_tok` and `reasoning_tok` cover the main agent
only, since Codex does not report them for the helper. Claude and Gemini rows give the counts their own
clients report, put on the same footing: for Gemini, whose client counts input without cache reads and
`in_tok` adds the cache reads (its output already includes thinking).
Gemini token rows count every try of a step, failed tries included.

## Earlier attempt on a Mac

`runs/codex-6.3-ultra-mac2/` and the first Gemini run were started on a Mac mini before the test moved to
the AWS machine. The comparison excludes those interrupted runs.

## Equal time for every run

The eleven extended runs each allowed one day per step. The experiment ended at different elapsed times. [Equal-time analysis](analysis/equal-time) counts consecutive passes by 39,025.725 seconds, the shortest time to the last included grade among the ten settings that stopped without an error. A pass at the boundary counts. Rounding to 10.84 hours would omit the last pass by Fable with a Sonnet helper. At the exact time, GPT-6.2 ultra solo had passed 359 steps, the other Codex settings 291 to 334, Gemini Neon high 65, and the Claude settings 15 to 38.
