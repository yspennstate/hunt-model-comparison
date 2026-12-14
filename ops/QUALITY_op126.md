# op126-v2-hard: quality notes from the model runs (14 Dec, 11:3x IL)

Data: data/*/steps.tsv, every graded step of every arm pulled at 09:25Z. A step's wall time is reward-file to
reward-file, so it includes container setup and the grader, not only the agent.

Agent limits per step (task.toml, 525 steps): 24 s to 480 s; most common 120 s (84 steps), 240 s (57), 150 s (52),
90 s (39). Report 6 said 45-240 s: wrong, the range is 24-480 s.

Misses so far (11 arms, graded steps only):
- out of time: s0001 (Fable max), s0002 (Opus max x2, Fable max canary), s0011 (Fable high), s0042 (Codex 6.3
  ultra, no helper), s0045 (Codex 6.3 high).
- wrong answer: s0028 (Codex 6.2 high, no helper). The only one.

Possible tight limits:
- s0042 and s0045 have 120 s agent limits.
- The 120 s block s0042-s0050 has median walls of 134-155 s across 3-6 arms, against 123-136 s for the 180 s and
  240 s steps before it.
- The two Codex timeouts fall inside that block. Worth reading the instructions of s0042-s0050 to see whether the
  limit or the work changed there.

Max-effort Claude never clears s0002 inside 240 s. With no limit, Opus max passed s0002-s0003, and Fable max needed
1,163 s for s0001. So at max effort the limit, not the mathematics, decides the time-limited Claude results.

To do: read s0042-s0050 instruction.md against s0036-s0041; compare oracle times for those steps from the cert run.

## Finding 1 (11:30 IL): limits shrink while the instances grow, in module 2 (s0026-s0050)
Read from task.toml and each instruction.md's JSON:

| steps | modulus | agent limit |
|---|---|---|
| s0030-s0033 | 4 | 180 s |
| s0034-s0041 | 8 | 180 s |
| s0042-s0048 | 16 | 120 s |
| s0049-s0050 | 32 | 120 s |

The limit drops by a third at the step where the modulus doubles. That step is where both Codex timeouts fall (s0042
and s0045), and it is where median walls rise. It may be deliberate (a method already found is reused, so later steps
are expected to be faster), but the work per step grows with the modulus. This is a design question for the hunt's
owner. It is not a grader fault: no arm has produced a wrong answer there.
Check before changing anything: the oracle's per-step time for s0041 against s0042 in the 0.24 certification run.
Checked 11:35 IL: in the 0.24 certification run the oracle's per-step wall stays at 29-40 s across s0038-s0050
(s0040 199 s is one outlier), including s0041 (69 s) to s0042 (40 s). So the reference does not slow down where the
modulus doubles, and the 120 s limit leaves it about three times the time it needs. The drop is a difficulty step for
the models, not a compute wall. No change recommended.
