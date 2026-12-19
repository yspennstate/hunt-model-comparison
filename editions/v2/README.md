# A State-of-the-Art Long-Horizon Benchmark: 525 Chained Computational Steps for Codex, Claude and Gemini

Yitzchak Shmalo

17 December 2026 · Second edition

[Read the paper](main.pdf) · [Source](main.tex) · [Table of notation](main.pdf#page=7) · [First edition](../../paper/main.pdf)

## Abstract

How far can an agent go before its first error or timeout? We compare twenty settings on the same sequence of 525 exact computations. With a deadline for each step, the longest run of correct answers was 144. With a day allowed for each step, the longest was 407 when the experiment stopped. Giving the eleven extended runs equal time reduces the leading score to 359. Four of them completed the same first 333 steps, using between 31.2 and 117.2 million recorded tokens. Each setting was run once. These observations describe one task and one set of stopping conditions.

## How to read the scores

The first wrong answer or timeout ends a run's score. A run that passes steps 1 through 11 and misses step 12 scores 11. A run stopped after 11 passes also scores 11, although the next answer remains unknown. Table 1 separates these outcomes.

Table 2 compares the eleven extended runs at the same elapsed time.

## Checking the numbers

The [recorded grades](../../analysis/owner-stop/result/steps.tsv), [summary](../../analysis/owner-stop/result/summary.tsv) and [matched runs](../../analysis/owner-stop/result/matched.tsv) preserve the observations used here. The twenty runs in Table 1 account for 2,163 grades, including 2,153 passes. Four additional interrupted trials are excluded. See [the common budget](../../analysis/equal-time/budget.json) and [token counts](../../analysis/equal-time/tokens_at_budget.json) for the equal-time comparison.

At the exact cutoff of 39,025.725 seconds Fable with a Sonnet helper had reached 29 passes. The dashed line in the figure uses 10.84 hours, or 39,024 seconds, when this run still had 28 passes. Section 4 explains the difference.

## Reading and rebuilding

The last page gives a section link and a separate link to the defining passage for each entry. The [notation record](main.notation.json) describes this PDF. Page 6 lists references, research and review contributions, funding and competing interests.

In a separate directory, put [main.tex](main.tex) alongside the [steps](fig_steps.pdf), [tokens](fig_tokens.pdf) and [time budget](fig_budget.pdf) figures. With a complete TeX installation, run the following command three times to resolve the references.

```
pdflatex -no-shell-escape -halt-on-error main.tex
```

The first edition and its figures remain in their original locations. This edition gives the stopping rules, the scope of the records and an example of a convention left implicit in step 12. It uses the same observations.
