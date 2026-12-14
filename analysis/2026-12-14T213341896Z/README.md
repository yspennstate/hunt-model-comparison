# OP126 at the requested stopping time

The [one-page study](Long-Horizon-Benchmarking.pdf) uses the last grade recorded before 21:33:41.896 UTC on 14 December 2026. It replaces the [16:55 snapshot](../2026-12-14T165500Z/) for the same experiment. The tests concern this version of the task. There is one run per setting and different start times, so neither a ranking of model abilities nor a causal estimate of helper use follows.

## What was measured

| Budget | Included settings | Consecutive passes | Mean per setting | Through first observed error or timeout |
|---|---:|---:|---:|---:|
| Original limits | 9 | 456 | 50.67 | 465 |
| One day per step | 11 | 1,697 | 154.27 | 1,698 |
| Both | 20 | 2,153 | 107.65 | 2,163 |

The primary score counts a positive grade up to the first nonpass. Time is wall time per graded step, including grading. Token means divide by the number of covered steps. Both time and tokens include an ordinary first miss or a timeout with a zero. The last provider quota error, ungraded work and later attempts on other steps are outside those denominators.

Four extended Claude runs ended with rate limits, four extended Codex runs and two Neon runs were still passing at the stop. Carbon failed step 12. Its next 15 positives after that miss are outside its score of 11. A GPT-6.3 ultra helper run had written an answer to step 364 by the cutoff. Its positive grade arrived at 21:34:01 UTC. The score at the cutoff is 363. Three late zeroes are outside the score too. The timestamps on grade records have one-second resolution. A grade whose whole second could straddle the cutoff would be set aside for inspection. No primary score relies on such a tie.

The stricter rule that rejects a positive grade with an exception changes three scores.

| Setting | Grade first | Stop at any exception |
|---|---:|---:|
| Timed GPT-6.3 ultra with helper available | 141 | 40 |
| Timed GPT-6.3 high with helper available | 44 | 42 |
| Extended Opus with Fable advisor | 16 | 15 |

Under this rule the two subtotals are 353 and 1,696. The combined figure becomes 2,049. Eight timed runs ended on the clock under the primary rule. The other timed run, GPT-6.2 high, missed step 28. The [full table](summary.json) retains the actual meter totals and both the 200-step and 333-step common windows.

## Checks on attribution

* The manifest lists 46 starts. The other 26 consist of 11 canaries, five setup records, six Gemini pilots and four interrupted trials. The interrupted trials encountered network allocation failures. They are preserved for diagnosis.
* We matched every one of 2,214 Docker step records to a separate enumeration of grade files, including eight pending records. We checked 141 primary Gemini grade records, including the later Carbon work, against the separate attempt export. The remaining 83 rows are Gemini pilots. This cross-check validates extraction of the same source events. It does not validate the mathematical grader.
* The source for Gemini separates attempts on graded steps from three final errors without grades. Counting retry usage supplied complete token records for the 70, 35 and 12 steps in the three reported Gemini denominators. The sum uses the recorded total plus the separate cache-read field, in accordance with the runner's convention.
* The Codex role census adds main and helper input and output once. Its aggregate meter matches the step records for all 1,923 included Codex steps. The separate cached and reasoning subtotals reconcile too. Role assignment uses the original session metadata. The old split disagreed even where the total was correct. A helper recorded usage on 874 steps. The high GPT-6.3 run allowed a helper but recorded no helper usage on any of its 45 measured steps. Providers differ in what they record as input, output and cache use. None of these counts are price or account quota measurements.
* The first 333 steps are the largest shared consecutive prefix of the four extended Codex runs. The comparison uses ratios of summed tokens and percent differences in summed wall time, with solo as the denominator. The chart shows per-setting medians over the whole observation period.

## Reproduce the table checks

Use Python 3.9 or later with the network disabled. Run the commands in a fresh copy of this directory. Only the standard library is needed. The five archive members are numeric records, event labels and pseudonymous trial IDs. No prompts, model traces, authentication data, answer keys or hidden graders are needed. The SHA-256 values in [checksums](checksums.json) bind the five member files and the study. Git clients on Windows may convert checked-out source files to CRLF. Hash the archive members directly for a byte comparison.

```sh
python3 -B unpack_tables.py
python3 -B verify_tables.py
python3 -B -m unittest -v test_verify_tables
```

Fifteen tests passed on the returned data. They exercise reordering and time zones, missing and duplicate grades, late positives, hidden flags, changed scores, token or role loss and time or ratio changes. The published code uses two other methods as well. The original extraction walks each prefix in order and checks against a reverse-order SQLite anti-join. The small verifier takes the first missing index in a set of qualifying steps.

## Original extraction

The three source hashes in checksums.json correspond to the local observation export, the reduced grade-file census and the per-attempt export. Retain those under the owner's test-data controls. To regenerate the five tables from those exact original inputs, place them under the indicated filenames in a fresh directory with the extraction scripts. The scripts verify all three digests. The smaller census contains only the two measurement tables needed from the fuller evidence archive.

```sh
python3 -B count_stop.py observations_214702.zip scores
python3 -B cross_attempts.py observations_214702.zip graded-2147.zip measurements
```

The study is rendered from summary.json and copy09.json using typeset_note.py with ReportLab, PyMuPDF and the Georgia and Arial fonts on macOS. The output was visually reviewed. The standalone page was also checked against the appendix supplied to the owner, including extracted text, pixels and link rectangles.

## What the task can establish

There are 21 groups of 25 steps. The first step of each group starts again. Consecutive grading enforces order, but the last answer does not depend on all earlier groups. A review found ambiguous instructions and acceptance of false prior values by the individual graders at steps 453–475. No reported prefix reached this region. Passing with the supplied reference and failing with an empty submission on Harbor 0.24 cannot by itself exclude such an error. This historical record remains independent of subsequent grader repairs.
