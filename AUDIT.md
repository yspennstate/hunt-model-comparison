# Audit of the hunt used in the four-model test (op126-v2, hard tier)

Read on the AWS box on 14 Dec 2026, from the tree certified under Harbor 0.24 at 03:53Z
(`opchain-op126-v2-hard`, PASS024). The test arms run byte-identical copies of its 525 step folders
(steps hash 3d19bdd7… in every arm copy). Only the network policy and the image differ between arms: each
arm's allowlist names its own model server, and the image bakes in the agent CLIs.

## Shape

- 525 steps in 21 modules of 25 steps each. Within a module every step reads the previous step's answer
  file, so a wrong answer breaks the rest of that module. Modules are independent of each other
  (`upstream` is null on every step).
- Every step is graded by its own `tests/grade.py`, which recomputes the answer exactly. Grading is
  pass/fail per step (`min_reward = 1.0`) and the final reward is the last step's.
- The hard tier differs from the small tier in two ways:
  - Hints in the step text are cut, and "Do your best." is added.
  - The agent gets 240 s per step instead of 1,800 s. The verifier gets 600 s per step.
- Environment: 4 CPUs, 8 GB RAM, no GPU. The only network is the arm's model server.

## The modules

| Module | Steps | What it asks (first line / keys) | Size |
|---|---|---|---|
| m1 | s0001–s0025 | Conditional covariance determinants of a random symmetric matrix over the field mod 10000019. | n 36 → 24,576 |
| m2 | s0026–s0050 | Faces, band, grammar, copies over a modulus. | text 3.1–3.7 KB |
| m3 | s0051–s0075 | Population, orders, offsets, slices, twists. | 3.6–4.1 KB |
| m4 | s0076–s0100 | Gates, drift, radius, width, length. | 3.0–3.1 KB |
| m5 | s0101–s0125 | Classes, size, width. | 3.2–3.3 KB |
| m6 | s0126–s0150 | Rank-q problem in n and width. | n 25 → 230 |
| m7 | s0151–s0175 | Classes, length, offset. | 2.7–2.9 KB |
| m8 | s0176–s0200 | Binary edge labels on a graph with chords, core, gates, a residue mark. | 3.8–3.9 KB |
| m9 | s0201–s0225 | Bits, modulus, order, width. | 2.7–2.8 KB |
| m10 | s0226–s0250 | Bits, degree, q, incoming value. | 2.3–2.4 KB |
| m11 | s0251–s0275 | Fields, groups, divisor, modulus. | 2.2–2.3 KB |
| m12 | s0276–s0300 | Band, chords, fans, height, modulus. | 3.0–3.1 KB |
| m13 | s0301–s0325 | Cycles, edge residue, groups, rank, size. | 3.4–3.5 KB |
| m14 | s0326–s0350 | Moduli, phases, a public integer N. | 2.3–2.5 KB |
| m15 | s0351–s0375 | Cells, colors, orders, phases, rotation. | 2.7–2.9 KB |
| m16 | s0376–s0400 | Graph profile mod 786433, B = p³, levels and components. | 2.3–2.5 KB |
| m17 | s0401–s0425 | Matching profile mod 998244353, holes, omitted, target. | 1.9–2.5 KB |
| m18 | s0426–s0450 | Profile mod 100000007, syndrome, score data. | 2.8 → 25.8 KB |
| m19 | s0451–s0475 | Rational vector data `q, y, u, r` over a denominator, exponents, groups. | 2.8 → 8.2 KB |
| m20 | s0476–s0500 | Rows, scale, target, starting from A = 1. | 2.3 → 21.9 KB |
| m21 | s0501–s0525 | Sites, edges, hub, span, target. | 3.0 → 15.9 KB |

## Where it is hard

- **Oracle timing does not show a compute wall.** In the certification oracle run (Harbor 0.24, 13 Dec 21:26Z to
  14 Dec 03:52Z, all 525 steps 1.0) the median step takes 27–50 s in every module, setup and verifier included.
  About a dozen steps took 190–310 s there, in either the solver phase or the verifier phase. They are stalls on
  the shared box (load about 40), not solver cost: s0011 took 200 s in that run and 21.5 s in an earlier oracle
  run of the same tree. The reference solution for every step is fast. So the hunt is hard because of what the
  agent has to work out, not because of compute:
  - the hint-free statements;
  - the chained answers (one wrong answer ends the module);
  - the 240 s budget to read, think, code and write each answer.
- **m1 grows to n = 24,576.** The reference handles the largest instance (s0025) in under a minute. A dense
  brute-force method would not, so late m1 steps need the structured method.
- **Box stalls can cost an agent a step.** The run records host load every 30 s and classifies each miss (see
  PROTOCOL.md) so that a stall is not scored as a model failure.
- **Late m18, m20 and m21 steps carry 16–26 KB of data in the text.** Reading the instance correctly
  under a 240 s budget is part of the test.
- **Chaining.** One wrong answer inside a module fails every later step of that module. With
  `min_reward = 1.0` on every step we expect Harbor to end the trial at the first miss, which makes the step
  reached the arm's score (to be confirmed on the first miss).
- **Measured so far.** Codex 6.3 ultra passed the first two steps on AWS (102 s and 226 s step time,
  verifier included). On the small tier on Mac 2 it passed s0001–s0010 at about one minute a step. No arm has
  yet reached m1's large-n tail.

## Issues found

1. **The 240 s agent limit is not stated in the hard-tier step text.** Only 50 of the small tier's steps
   name a limit (120–450 s), and none of the hard tier's do. This should be disclosed (company QA rule
   QA06). It does not change the test, since every arm runs under the same limit, but the paper says so.
2. **The certified hard tree is no-network with a bare image.** That is right for certification but cannot
   run an agent. Each arm copy adds an allowlist for its model server, a pinned sidecar host, the agent CLI
   and a managed setting that turns off web tools. `nonet_check.py` passes on all six copies.
3. Graders have no timing code; the time limit is enforced by Harbor's agent timeout alone.
