# A State-of-the-Art Long-Horizon Benchmark: 525 Chained Computational Steps for Codex, Claude and Gemini

This repository compares state-of-the-art Codex, Claude and Gemini agents on one long-horizon task, a
525-step chained computation (the op126 hunt), and records the score, time and tokens of every step. All runs are on one AWS machine with no internet access: Codex and Claude under
Harbor, Gemini under its own driver.

[Final stop report](analysis/owner-stop/Long_Horizon_Benchmarking.pdf) · [Metrics](analysis/owner-stop/Hunt_data.zip) · [Replay and cutoff](analysis/owner-stop/README.md)

The comparison ended on 14 December 2026. The cutoff is 21:33:41 UTC. Twenty settings earned 2,153 consecutive passes across the same 525-step task. Four interrupted trials are separate. The final data supersede the live snapshots below.

## Why it is a state-of-the-art benchmark

- **Long horizon.** The task is 525 steps in 21 modules of 25, and each step reads the answers the earlier steps wrote. One wrong answer ends its module, so a score counts unbroken, exactly correct work. The best run passed 407 steps in a row.
- **Hard computations.** Every step is an exact computation over a structure large enough that the agent has to choose the algorithm itself. The step text states the object and the required output, never the method. The modules cover:
  - determinants of covariance matrices over a finite field;
  - weighted sums over subsets, sign assignments and matchings, under residue and parity constraints;
  - classes of label words up to rotation;
  - exact moments and probabilities for random graphs, percolation-type edge models and threshold models;
  - maximum-score supports, counted with their multiplicity.

  These call for dynamic programming, transfer matrices, character sums and symmetry reduction, together with modular arithmetic.
- **Exact grading, no shortcuts.** Each step is graded by its own program, which recomputes the answer. The reference solution scores 1.0 on every step and an empty agent scores 0.0. The agents run in containers with no internet, reaching only their model's server. All of them get the same machine and the same task.
- **Frontier agents.** The comparison covers GPT-6.3 and GPT-6.2 in Codex at ultra, extra-high and high reasoning, Claude Opus 5.5 and Fable 5.2 in Claude Code, and Gemini Neon and Carbon.

## The hunt

`hunt/op126-v2-hard/` holds the task as the agents see it: `task.toml`, the image definition in
`environment/`, and the 525 step texts in `steps/sNNNN/instruction.md`. The reference solutions and the
graders are not in this repository.

- 525 steps in 21 modules of 25. Within a module each step reads the answer the step before wrote, so a
  wrong answer makes the rest of its module unpassable. A module's first step does not read the previous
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

Two rounds:

1. With a time limit per step (24 to 480 seconds, set when the task was built). These runs have ended.
2. With one day per solver step. The operator stopped six unbroken streaks. Four Claude settings had reached service limits and Carbon had already missed a grade.

The archived live snapshot in `data/summary.tsv` has one row per arm: steps graded, steps solved in a row, the first miss, the step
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

## The paper

`paper/main.tex` and `paper/main.pdf` are a one-page summary with the two figures, drawn from a fixed
snapshot of `data/summary.tsv` taken at 14:30 Israel time on 14 December 2026. The final stop report and all measured data are linked above.

## Earlier attempt on a Mac

`runs/codex-6.3-ultra-mac2/` and the first Gemini run were started on a Mac mini before the test moved to
the AWS machine. Those runs were stopped and are kept only as a record; they are not part of the comparison.

## Equal time for every run

The runs without a per-step limit did not all get the same amount of time: Codex and Gemini Neon were stopped at the cutoff after 11.4 to 12.6 hours, and the four Claude runs hit their usage limit after 10.8 to 11.6 hours. [analysis/equal-time](analysis/equal-time) gives every run the same whole-hunt budget of 10.84 hours, the earliest of these runs to be cut off, and counts the steps it had passed in a row by then. Nothing is rerun; the counts come from the recorded time of each graded step. Within 10.84 hours, GPT-6.2 at ultra effort passed 359 steps, the other Codex settings 291 to 334, Gemini Neon at high effort 65, and the Claude settings 15 to 38.
